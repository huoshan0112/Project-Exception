using System;
using System.Diagnostics;
using UnityEngine;
using UnityEngine.Rendering;
using Debug=UnityEngine.Debug;

// Only constructed for -icePace. Avoid formatting, synchronous readbacks
// and file IO while measuring. The native timing stream can lag by several
// frames, so its samples are reported separately from the route clock.
sealed class IceFrameTrace : IDisposable
{
    struct Span
    {
        public double input,mirrors,main,total;
        public int section,draws;
    }
    readonly Span[] spans;
    readonly FrameTiming[] native=new FrameTiming[1];
    readonly double[] gpu;
    readonly Camera camera;
    readonly bool logRows;
    readonly Stopwatch clock=new Stopwatch();
    int lastDraws,collections,rendered,gpuCount;
    long memory;
    ulong lastTimestamp;
    public IceFrameTrace(Camera camera,int count,bool logRows){
        this.camera=camera;
        this.logRows=logRows;
        spans=new Span[count];
        gpu=new double[count];
        RenderPipelineManager.endCameraRendering+=Rendered;
    }
    void Rendered(ScriptableRenderContext context,Camera cam){
        if(cam==camera)rendered++;
    }
    public void Dispose(){RenderPipelineManager.endCameraRendering-=Rendered;}
    public void Start(){
        rendered=0;
        memory=UnityEngine.Profiling.Profiler.GetTotalAllocatedMemoryLong();
        collections=GC.CollectionCount(0);
        clock.Restart();
    }
    public void Moved(int frame,int section,int draws){
        spans[frame].section=section;
        spans[frame].input=clock.Elapsed.TotalMilliseconds;
        lastDraws=draws;
    }
    public void Reflected(int frame,int draws){
        spans[frame].draws=draws-lastDraws;
        spans[frame].mirrors=clock.Elapsed.TotalMilliseconds-spans[frame].input;
    }
    public void Submitted(int frame){
        spans[frame].main=clock.Elapsed.TotalMilliseconds-spans[frame].mirrors-spans[frame].input;
        if(logRows)FrameTimingManager.CaptureFrameTimings();
    }
    public double Finish(int frame){
        double elapsed=clock.Elapsed.TotalMilliseconds;
        spans[frame].total=elapsed;
        if(logRows && FrameTimingManager.GetLatestTimings(1,native)==1 &&
           native[0].frameStartTimestamp!=lastTimestamp && native[0].gpuFrameTime>0){
            lastTimestamp=native[0].frameStartTimestamp;
            gpu[gpuCount++]=native[0].gpuFrameTime;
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
        Debug.Log($"ICE_ROUTE_STATS {rendered} {late} {stall} {peak} {spans[peak].section} {gc} {memory} {allocated}");
        if(logRows){
            if(gpuCount!=0){
                Array.Sort(gpu,0,gpuCount);
                Debug.Log(FormattableString.Invariant($"ICE_GPU {gpuCount} {gpu[gpuCount/2]:F3} {gpu[Mathf.CeilToInt(gpuCount*.95f)-1]:F3} {gpu[gpuCount-1]:F3}"));
            }else Debug.Log("ICE_GPU unavailable");
            for(int i=0;i<expected;i++){
                var t=spans[i];
                Debug.Log(FormattableString.Invariant($"ICE_SPAN {i} {t.section} {t.draws} {t.input:F3} {t.mirrors:F3} {t.main:F3} {t.total:F3}"));
            }
        }
        return rendered==expected && expected==spans.Length;
    }
}
