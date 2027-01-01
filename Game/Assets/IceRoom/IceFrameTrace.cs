using System;
using System.Diagnostics;
using UnityEngine;
using UnityEngine.Rendering;
using Debug=UnityEngine.Debug;

// Only constructed for -icePace. Write the report after the final frame.
// Completion probes are opt-in. Native timing can lag the route clock by
// several frames and is reported separately.
sealed class IceFrameTrace : IDisposable
{
    struct Span
    {
        public double input,mirrors,main,total;
        public int section,draws,mask,fan,pixels,saved;
        public byte windowFaults;
        public FrameTiming timing;
    }
    // Diagnostic only. A single native-format pixel identifies completion
    // of the target write. The callback latency includes player-loop polling,
    // driver and bus work, so this does not estimate per-frame GPU time.
    sealed class Backlog
    {
        readonly AsyncGPUReadbackRequest[] requests;
        readonly int[] queued;
        readonly double[] waits;
        readonly bool bound;
        int head,tail,failures,forced,peak,peakAt;
        long started;
        public Backlog(int count,bool bound){
            requests=new AsyncGPUReadbackRequest[count];
            queued=new int[count];
            waits=new double[count];
            this.bound=bound;
        }
        public void Warm(RenderTexture target){
            var ready=AsyncGPUReadback.Request(target,0,0,1,0,1,0,1);
            ready.WaitForCompletion();
            if(!ready.done || ready.hasError)failures++;
            started=Stopwatch.GetTimestamp();
        }
        void Retire(){
            while(head<tail){
                if(!requests[head].done)break;
                if(requests[head].hasError)failures++;
                head++;
            }
        }
        public void Mark(RenderTexture target,int frame){
            Retire();
            var start=Stopwatch.GetTimestamp();
            requests[tail++]=AsyncGPUReadback.Request(target,0,0,1,0,1,0,1);
            queued[frame]=tail-head;
            if(peak<queued[frame]){peak=queued[frame];peakAt=frame;}
            if(bound && tail-head>2){
                requests[head].WaitForCompletion();
                forced++;
                Retire();
            }
            waits[frame]=(Stopwatch.GetTimestamp()-start)*1000.0/Stopwatch.Frequency;
        }
        public bool Report(Span[] frames,int count,bool logRows){
            Retire();
            var stamp=Stopwatch.GetTimestamp();
            while(head<tail){
                int old=head;
                requests[head].WaitForCompletion();
                Retire();
                if(head==old){failures++;break;}
            }
            long stop=Stopwatch.GetTimestamp();
            double drain=(stop-stamp)*1000.0/Stopwatch.Frequency;
            double total=(stop-started)*1000.0/Stopwatch.Frequency;
            double sum=0,worst=0;
            for(int i=0;i<count;i++){
                sum+=waits[i];
                worst=Math.Max(worst,waits[i]);
                var f=frames[i];
                double remaining=f.total-f.input-f.mirrors-f.main-waits[i];
                if(logRows)Debug.Log(FormattableString.Invariant($"ICE_LEAD_ROW {i} {queued[i]} {waits[i]:F3} {remaining:F3}"));
            }
            Debug.Log(FormattableString.Invariant($"ICE_LEAD {bound} {head} {failures} {peak} {peakAt} {forced} {sum:F3} {worst:F3} {drain:F3}"));
            Debug.Log(FormattableString.Invariant($"ICE_COMPLETED {head} {total:F3} {total/Math.Max(1,count):F3}"));
            return failures==0 && head==count && tail==count;
        }
    }
    readonly Backlog backlog;
    readonly Span[] spans;
    readonly FrameTiming[] native=new FrameTiming[1];
    readonly double[] gpu;
    readonly Camera camera;
    readonly bool logRows;
    readonly Stopwatch clock=new Stopwatch();
    int lastDraws,collections,rendered,gpuCount;
    long memory;
    int unfocused, resized;
    bool window;
    ulong lastTimestamp;
    public IceFrameTrace(Camera camera,int count,bool logRows){
        this.camera=camera;
        this.logRows=logRows;
        var args=Environment.GetCommandLineArgs();
        bool bound=Array.IndexOf(args,"-iceDrain")>=0;
        if(bound || Array.IndexOf(args,"-iceLead")>=0){
            if(!camera.targetTexture || camera.enabled || !SystemInfo.supportsAsyncGPUReadback){
                Debug.LogError("Completion sampling requires a manual target and async readback");
                Application.Quit(24);
            }else backlog=new Backlog(count,bound);
        }
        spans=new Span[count];
        gpu=new double[count];
        RenderPipelineManager.endCameraRendering+=Rendered;
    }
    void Rendered(ScriptableRenderContext context,Camera cam){
        if(cam==camera)rendered++;
    }
    public void Dispose(){RenderPipelineManager.endCameraRendering-=Rendered;}
    public void Start(){
        backlog?.Warm(camera.targetTexture);
        rendered=0;
        window=camera.enabled && !camera.targetTexture;
        memory=UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong();
        collections=GC.CollectionCount(0);
        clock.Restart();
    }
    public void Pause(){RenderPipelineManager.endCameraRendering-=Rendered;}
    public void Resume(){
        RenderPipelineManager.endCameraRendering+=Rendered;
        clock.Restart();
    }
    public void Moved(int frame,int section,int draws){
        spans[frame].section=section;
        spans[frame].input=clock.Elapsed.TotalMilliseconds;
        lastDraws=draws;
    }
    public void Reflected(int frame,IceGlass glass){
        spans[frame].draws=glass.Draws-lastDraws;
        spans[frame].mask=glass.PassMask;
        spans[frame].fan=glass.FanMask;
        spans[frame].pixels=glass.Pixels;
        spans[frame].saved=glass.Savings;
        spans[frame].mirrors=clock.Elapsed.TotalMilliseconds-spans[frame].input;
    }
    public void Submitted(int frame){
        spans[frame].main=clock.Elapsed.TotalMilliseconds-spans[frame].mirrors-spans[frame].input;
        backlog?.Mark(camera.targetTexture,frame);
        if(logRows)FrameTimingManager.CaptureFrameTimings();
    }
    public double Finish(int frame){
        if(window){
            // Sample focus at the same instant as the original counters.
            // Keep all Unity logging outside the measured loop.
            if(!Application.isFocused){unfocused++;spans[frame].windowFaults|=1;}
            if(Screen.width!=1280 || Screen.height!=720){resized++;spans[frame].windowFaults|=2;}
        }
        double elapsed=clock.Elapsed.TotalMilliseconds;
        spans[frame].total=elapsed;
        if(logRows && FrameTimingManager.GetLatestTimings(1,native)==1 &&
           native[0].frameStartTimestamp!=lastTimestamp && native[0].gpuFrameTime>0){
            lastTimestamp=native[0].frameStartTimestamp;
            gpu[gpuCount++]=native[0].gpuFrameTime;
            spans[frame].timing=native[0];
        }
        clock.Restart();
        return elapsed;
    }
    public bool Report(int expected){
        int gc=GC.CollectionCount(0)-collections;
        long allocated=UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong();
        int peak=0,late=0,stall=0;
        for(int i=0;i<expected;i++){
            if(spans[i].total>spans[peak].total)peak=i;
            if(spans[i].total>1000.0/30)late++;
            if(spans[i].total>50)stall++;
        }
        bool complete=backlog==null || backlog.Report(spans,expected,logRows);
        if(window){
            var args=Environment.GetCommandLineArgs();
            bool cold=Array.IndexOf(args,"-iceCold")>=0;
            Debug.Log($"ICE_WINDOW {cold} {unfocused} {resized} {QualitySettings.vSyncCount}");
            // Inclusive first and exclusive last frame of each bad interval.
            // The peak is local to the interval. Focus is sampled at frame
            // end, so this is a correlation, not a causal classification.
            for(int first=0;first<expected;){
                byte faults=spans[first].windowFaults;
                if(faults==0){first++;continue;}
                int end=first+1,worst=first;
                while(end<expected && spans[end].windowFaults==faults){
                    if(spans[end].total>spans[worst].total)worst=end;
                    end++;
                }
                Debug.Log(FormattableString.Invariant($"ICE_FOCUS_RANGE {first} {end} {faults} {worst} {spans[worst].section} {spans[worst].total:F3}"));
                first=end;
            }
        }
        Debug.Log($"ICE_ROUTE_STATS {rendered} {late} {stall} {peak} {spans[peak].section} {gc} {memory} {allocated}");
        if(logRows){
            if(gpuCount!=0){
                Array.Sort(gpu,0,gpuCount);
                Debug.Log(FormattableString.Invariant($"ICE_GPU {gpuCount} {gpu[gpuCount/2]:F3} {gpu[Mathf.CeilToInt(gpuCount*.95f)-1]:F3} {gpu[gpuCount-1]:F3}"));
            }else Debug.Log("ICE_GPU unavailable");
            for(int i=0;i<expected;i++){
                var t=spans[i];
                Debug.Log($"ICE_PLANES {i} {t.mask} {t.fan} {t.pixels} {t.saved}");
                // Arrival index only. These measurements can be several
                // frames behind the application and have their own clock.
                var sample=t.timing;
                if(sample.frameStartTimestamp!=0)
                    Debug.Log(FormattableString.Invariant($"ICE_NATIVE {i} {sample.frameStartTimestamp} {sample.cpuMainThreadFrameTime:F3} {sample.cpuMainThreadPresentWaitTime:F3} {sample.cpuRenderThreadFrameTime:F3} {sample.gpuFrameTime:F3}"));
                Debug.Log(FormattableString.Invariant($"ICE_SPAN {i} {t.section} {t.draws} {t.input:F3} {t.mirrors:F3} {t.main:F3} {t.total:F3}"));
            }
        }
        return complete && rendered==expected && expected==spans.Length;
    }
}
