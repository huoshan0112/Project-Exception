using System;
using System.Collections;
using ProjectException;
using UnityEngine;

namespace NightBridge
{
    public sealed partial class NightBridgeLab
    {
        bool checking;

        static void Check(bool valid,string reason)
        {
            if(!valid) throw new InvalidOperationException(reason);
        }

        void TestInput(int i)
        {
            int step=view.Session.Step;
            view.Pick(i);
            Confirm();
            Paint();
            Check(view.Session.Step==step+1,"Action failed "+i+" at "+step);
        }

        void Exercise()
        {
            foreach(ScheduleMode mode in Enum.GetValues(typeof(ScheduleMode)))
            {
                var live=new GameSession(mode);
                live.Advance(GameSession.Midnight*3);
                var restored=GameSession.Load(live.Save());
                live.Advance(GameSession.End);
                restored.Advance(GameSession.End);
                Check(live.NextRound().Save()==restored.NextRound().Save(),"Snapshot continuation "+mode);
            }
            Check(Inspect()==Clearance.Safe,"Initial visibility");
            foreach(var target in targets)
            {
                Vector3 pixel=eye.WorldToScreenPoint(AimPoint(target));
                Check(pixel.z>0 && pixel.x>0 && pixel.x<Screen.width && pixel.y>0 && pixel.y<Screen.height,"Off screen "+target.name);
                Check(PickTarget(eye.ScreenPointToRay(pixel))==target,"Target hidden "+target.name);
            }
            Check(CommandFor(guard)==5 && CommandFor(courier)==2 && CommandFor(clock)==3 && CommandFor(crate)==1,"Crew bindings");
            Orbit(new Vector2(110,400));
            Check(view.Yaw>0 && pitch== -9,"Look clamps");
            RestartLab();
            var obstacle=GameObject.CreatePrimitive(PrimitiveType.Cube);
            obstacle.transform.position=observer.position+new Vector3(.25f,2.2f,-1.8f);
            Physics.SyncTransforms();
            PositionCamera();
            Check(cameraDistance<2,"Camera collision");
            obstacle.transform.position=new Vector3(-1.1f,1.3f,-2.5f);
            Check(Inspect()==Clearance.Hidden,"Sight blocker");
            obstacle.transform.position=new Vector3(-2.2f,1.7f,0);
            obstacle.transform.localScale=Vector3.one*.2f;
            view.Pick(1);
            PreviewAction();
            Check(forecast.Step==0 && view.Session.Trace.Count==0,"Blocked forecast");
            Confirm();
            Check(Inspect()==Clearance.Occupied && view.Session.Step==0 && view.Session.Guard.Position==3,"Occupied post");
            obstacle.SetActive(false);
            Destroy(obstacle);
            deck.enabled=false;
            Check(Inspect()==Clearance.NoFloor,"Missing floor");
            deck.enabled=true;
            for(int i=0;i<10;i++) TestInput(0);
            Check(!view.Session.Won && !guard.gameObject.activeSelf,"Idle failure");
            view.Reset(); Paint();
            TestInput(4);
            Check(halos[1].gameObject.activeSelf && !halos[0].gameObject.activeSelf,"Delay marker");
            for(int i=1;i<10;i++) TestInput(0);
            Check(view.Session.Won && view.Session.Guard.Health==1,"Blue delay");
            view.Reset(); Paint();
            for(int i=0;i<7;i++) TestInput(0);
            Check(cracks[0].gameObject.activeSelf && cracks[1].gameObject.activeSelf,"Both standoffs cracked");
            TestInput(1);
            Check(exchange.gameObject.activeSelf,"Spatial fold");
            Check(guard.position.x>0 && crate.position.x<0 && view.Session.Guard.Health==2,"Evade");
            TestInput(1);
            TestInput(0);
            Check(view.Session.Won && guard.position.x<0 && crate.position.x>0,"Return");
            RestartLab();
            TestInput(2);
            Check(lifeLink.gameObject.activeSelf,"Vital link");
            RestartLab();
            Check(!exchange.gameObject.activeSelf && !lifeLink.gameObject.activeSelf && !cracks[0].gameObject.activeSelf,"Reset effects");
            Check(view.Session.Step==0 && view.Session.Trace.Count==0,"Reset");
        }

        IEnumerator CheckRuntime()
        {
            // Runs only on a standalone player explicitly launched for verification.
            yield return null;
            try { Exercise(); }
            catch(Exception ex)
            {
                Debug.LogException(ex);
                Application.Quit(1);
                yield break;
            }
            // A hidden batch player has no readable swap chain. Render the scene independently of IMGUI.
            var rt=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32);
            eye.targetTexture=rt;
            eye.Render();
            var image=new Texture2D(rt.width,rt.height,TextureFormat.RGB24,false);
            var previous=RenderTexture.active;
            RenderTexture.active=rt;
            image.ReadPixels(new Rect(0,0,rt.width,rt.height),0,0);
            image.Apply();
            RenderTexture.active=previous;
            eye.targetTexture=null;
            rt.Release();
            Destroy(rt);
            int warm=0,cool=0,broken=0;
            foreach(Color32 c in image.GetPixels32())
            {
                if(c.r>100 && c.r>c.b*1.4f) warm++;
                if(c.b>90 && c.b>c.r*1.3f) cool++;
                if(c.r>230 && c.b>230 && c.g<25) broken++;
            }
            Debug.Log("Bridge pixel counts "+warm+" "+cool+" "+broken);
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(Application.temporaryCachePath,"NightBridge-check.png"),image.EncodeToPNG());
            Destroy(image);
            if(warm<150 || cool<150 || broken>500)
            {
                Debug.LogError("Unexpected bridge render");
                Application.Quit(2);
                yield break;
            }
            Debug.Log("NIGHTBRIDGE_CHECK_OK "+Application.temporaryCachePath);
            Application.Quit(0);
        }
    }
}
