using System.Collections;
using System.Linq;
using System.IO;
using ProjectException;
using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.InputSystem.LowLevel;

namespace Jiangwan
{
    public sealed partial class Station
    {
        bool reviewing;
        void SetupReview()
        {
            if(!Application.isEditor && System.Environment.GetCommandLineArgs().Contains("-stationReview"))
            {
                reviewing=true; Application.runInBackground=true; StartCoroutine(Review());
            }
        }
        void Check(bool ok,string name)
        {
            if(!ok){Debug.LogError("FAILED "+name); Application.Quit(2); throw new System.Exception(name);}
            Debug.Log("JIANGWAN_PASS "+name);
        }
        IEnumerator Photo(string file)
        {
            yield return null; yield return new WaitForEndOfFrame();
            var img=new Texture2D(Screen.width,Screen.height,TextureFormat.RGB24,false);
            img.ReadPixels(new Rect(0,0,Screen.width,Screen.height),0,0);
            img.Apply();
            var png=img.EncodeToPNG();
            Check(png.Length>Screen.width*Screen.height/20,"render "+file);
            File.WriteAllBytes(Path.Combine(Application.persistentDataPath,file+".png"),png);
            Destroy(img);
            Debug.Log("JIANGWAN_SHOT "+file);
        }
        IEnumerator Go(TrainMove move)
        {
            var site=Device(field.Position,move);
            Check(site!=null,"available "+move);
            for(int n=0;n<60 && Crossing;n++){Step(.03f);yield return null;}
            Select(site);
            for(int n=0;n<200 && hero.pos!=site.at;n++){Step(.03f);yield return null;}
            Check(hero.pos==site.at && Use(site,move),"walk + "+move);
        }
        IEnumerator Press(Key key)
        {
            reviewing=false;
            InputSystem.QueueStateEvent(Keyboard.current,new KeyboardState(key));
            yield return null;
            InputSystem.QueueStateEvent(Keyboard.current,new KeyboardState());
            yield return null;
            reviewing=true;
        }
        IEnumerator Click(Vector2 point)
        {
            var mouse=Mouse.current;
            var state=new MouseState{position=new Vector2(point.x*scale,Screen.height-point.y*scale)};
            InputSystem.QueueStateEvent(mouse,state.WithButton(MouseButton.Left));
            yield return null; yield return new WaitForEndOfFrame();
            InputSystem.QueueStateEvent(mouse,state.WithButton(MouseButton.Left,false));
            yield return null;
        }
        IEnumerator Cooperation(bool first)
        {
            StartSession();intro=false;
            foreach(var m in new[]{TrainMove.Ticket,TrainMove.Enter,TrainMove.Read,TrainMove.Tape,TrainMove.East,
                TrainMove.SignTunnel,TrainMove.Hall}) yield return Go(m);
            Advance(12);
            for(int i=0;i<140;i++)Step(.05f);
            var willing=field.Passengers(12).Where(p=>field.RequestStatus(p.Key,false,12)=="").ToArray();
            Check(willing.Length>=2,"alternative supporters");
            var helper=cast[first?willing.First().Key:willing.Last().Key];
            Talk(helper);
            for(int i=0;i<60;i++)Step(.05f);
            Check(Near(helper) && chat==helper.key,"walk to fellow passenger");
            if(first) yield return Photo("JW6");
            Check(Ask(helper.key,false) && field.News.Any(line=>line.Contains("应你的请求")),"in-person agreement");
            Advance(16);
            for(int i=0;i<120;i++)Step(.04f);
            Check(proposal!=null && Near(cast[proposal]),"passenger seeks tape");
            Talk(cast[proposal]);
            if(first) yield return Photo("JW7");
            var borrowedBy=cast[proposal].name;
            Check(Give(proposal) && !field.HasTape,"real handoff");
            var channel=field.News.Where(line=>line.StartsWith("17′ ") && line.Contains("广播")).ToArray();
            Check(channel.Length==1 && field.Platform=="东","one final broadcast");
            Debug.Log("JIANGWAN_BRANCH "+borrowedBy+" / "+channel[0]);
            if(first)
                Check(channel[0].Contains(borrowedBy+" · 回放东站广播"),"borrower changed channel");
            else
                Check(!channel[0].Contains(borrowedBy) && channel[0].Contains(" · 广播东站台") &&
                    field.Passengers(17).Any(p=>p.Name==borrowedBy && p.Tape),"earlier ally preserves tape");
            Advance(18);
            Check(field.TunnelOpen,"borrower secured tunnel");
        }
        IEnumerator Review()
        {
            Debug.Log("JIANGWAN_PATH "+Application.persistentDataPath);
            yield return Photo("JW0");
            yield return Press(Key.Enter);
            Check(!intro,"keyboard start");
            yield return Press(Key.Escape);
            Check(paused,"keyboard pause");
            yield return Press(Key.Escape);
            Check(!paused,"keyboard resume");
            Check(cast.Count>1,"passengers "+cast.Count);
            Check(!Use(Device(TrainRoom.Street,TrainMove.Ticket),TrainMove.Ticket),"no remote pickup");
            var kiosk=Device(TrainRoom.Street,TrainMove.Ticket);
            yield return Click(ScreenAt(kiosk.at,2.15f));
            Check(pending==kiosk,"mouse destination");
            for(int j=0;j<65;j++)Step(.03f);
            yield return Click(new Vector2(W-152,H-87));
            Check(field.HasTicket,"mouse action");
            yield return Go(TrainMove.Enter);
            yield return Go(TrainMove.Leave);
            Check(field.PlayerWithdrew && !Send("Enter"),"withdrawal final");
            StartSession();intro=false;
            yield return Go(TrainMove.Ticket);
            yield return Go(TrainMove.Enter);
            yield return Go(TrainMove.Read);
            yield return Photo("JW1");
            yield return Go(TrainMove.Tape);
            yield return Go(TrainMove.East);
            yield return Go(TrainMove.SignTunnel);
            Advance(15);
            for(int i=0;i<120;i++){Step(.04f);yield return null;}
            yield return Photo("JW2");
            Advance(16);
            yield return Go(TrainMove.ReplayEast);
            Advance(18);
            for(int i=0;i<130;i++){Step(.04f);yield return null;}
            Check(field.TunnelOpen && field.Holder=="player","tunnel");
            yield return Photo("JW3");
            var routeSite=sites.First(p=>p.road=="tunnel");
            Select(routeSite);
            for(int i=0;i<90;i++){Step(.04f);yield return null;}
            Check(Travel(routeSite)&&session.AtFerry && session.Minute==19,"arrival");
            yield return Photo("JW4");
            StartSession(); intro=false;
            for(int i=0;i<15;i++) {Advance(session.Minute+1);for(int j=0;j<60;j++)Step(.08f);yield return null;}
            Check(field.Outcome==TrainOutcome.Seal && field.Holder!="player","unattended");
            yield return Photo("JW5");
            yield return Cooperation(true);
            yield return Cooperation(false);
            StartSession();intro=false;
            foreach(var m in new[]{TrainMove.Ticket,TrainMove.Enter,TrainMove.Read,TrainMove.West,
                TrainMove.SignEvacuation}) yield return Go(m);
            Check(field.WestClaim.Contains("撤离"),"sign evacuation");
            Advance(18);
            var closed=sites.First(p=>p.road!=null && !field.Roads.First(r=>r.Key==p.road).Open);
            for(int n=0;n<130;n++) Step(.04f);
            Select(closed);
            for(int n=0;n<120;n++) Step(.04f);
            Check(Reach(closed) && !Travel(closed) && !session.AtFerry,"blocked exit");
            yield return Photo("JW8");
            Debug.Log("JIANGWAN_OK");
            Application.Quit(0);
        }
    }
}
