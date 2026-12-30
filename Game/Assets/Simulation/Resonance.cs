using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        sealed class Moment
        {
            internal string Key, Other, Text;
            internal TurningPoint Theme;
            internal int Stake;
            internal bool Chose, Defensive;
        }
        static readonly string[] powers={"无","清点","前提","合奏","先后","旁观","排演"};
        void Scene(Citizen a,Citizen b,TurningPoint theme,int stake,bool chose,bool defensive,string reason)
        {
            var life=minds[a];
            string key=a.Mind.Round+"/"+Day+"/"+a.Id+"/"+b.Id+"/"+theme+"/"+(chose ? "choice" : "event");
            if(life.Today.Any(x=>x.Key==key)) return;
            life.Today.Add(new Moment { Key=key, Other=b.Id, Theme=theme, Stake=stake, Chose=chose,
                Defensive=defensive, Text="第 "+Day+" 天"+a.Name+"与"+b.Name+" · "+reason });
        }
        void Experience(Citizen worker,Citizen host,bool served)
        {
            var job=jobs[worker];
            if(!served)
            {
                Scene(worker,host,TurningPoint.Promise,26,true,true,"为了另一项安排，没去答应的岗位");
                Scene(host,worker,TurningPoint.Abandonment,26,false,true,"等的人没有来");
                return;
            }
            bool risk=worker.Left>0 && Horizon(worker,worker.Done)>=8-Day;
            if(!job.Owed && (risk || job.Amends || job.Aware))
                Scene(worker,host,TurningPoint.Sacrifice,risk ? 28 : 18,true,false,
                    risk ? "自己剩余的班次已经吃紧，仍然出手相助" : "不求回报地补上了缺口");
            if(job.Owed && Link(worker,host).Hurt>0 && risk)
                Scene(worker,host,TurningPoint.Trust,28,true,false,"明知被辜负，仍守住自己答应的班次");
            if(job.Owed && risk)
                Scene(worker,host,TurningPoint.Promise,22,true,false,"时间不够了，仍然兑现承诺");
            var t=Link(host,worker);
            if(t.Hurt>0 || t.Received>=1)
                Scene(host,worker,TurningPoint.Trust,t.Hurt>0 ? 29 : 18,contacted[host].Contains(worker),false,
                    t.Hurt>0 ? "曾经受过伤，又把事情交给了对方" : "熟悉的人再次赶来");
        }
        void Consider(Citizen a)
        {
            var life=minds[a];
            foreach(var e in life.Today)
            {
                life.Scenes.Add(e);
                var b=Find(e.Other);
                var t=Link(a,b);
                int fit=Resonance(a,e,t);
                int bond=Math.Min(30,(t.Weight+t.Respect+t.Fear)/3);
                // Replaying an identical choice with the same person brings less insight.
                int repeated=life.Open.Count(p=>p.Scenes.Any(m=>m.Other==e.Other && m.Theme==e.Theme && m.Defensive==e.Defensive));
                int similar=life.Scenes.Count(x=>x!=e && x.Other==e.Other && x.Theme==e.Theme && x.Chose==e.Chose);
                int stake=Math.Max(0,e.Stake-6*Math.Min(3,repeated)-4*similar);
                int strength=fit+bond+e.Stake;
                if(fit>=30 && bond>=16 && e.Chose) RecallScene(a,e,GrowthEnabled?RecallStrength(a,e,strength):strength);
                Reconsider(a,b,e,fit,bond);
                if(GrowthEnabled) LearnFromChoice(a,b,e,fit,bond);
                if(life.Power.Resolved || life.Power.Declined || Has(a,Reflex.Handoff)) continue;

                bool settled=life.Power.Active && e.Theme==TurningPoint.Truth && !e.Defensive &&
                    lives[a].Changes>=3 && t.Guilt==0 && t.Hurt==0;
                bool weary=life.Fatigue>=8 && lives[a].Continuity>=3 && e.Defensive &&
                    a.Temper.Caution>t.Gratitude+40;
                var choice=settled ? AwakeningChoice.Resolve : weary ? AwakeningChoice.Decline : AwakeningChoice.Accept;
                choice=Intention(a,b,e,choice);
                if(life.Power.Active && choice!=AwakeningChoice.Resolve) continue;
                bool guarded=e.Defensive;
                if(GrowthEnabled && !life.Power.Awakened)
                {
                    int direction=Direction(a,b,e);
                    if(direction<=-20 || (direction<18 && a.Temper.Caution>a.Temper.Solidarity+30))
                        guarded=true;
                    else if(direction>=32) guarded=false;
                }
                bool changed=life.Power.Face(e.Key,e.Theme,fit,bond,stake,e.Chose,guarded,choice);
                string audit=a.Name+" · "+b.Name+" · "+e.Text+" · "+
                    (!e.Chose ? "尚未作出选择" : fit<30 ? "与执念关联弱" : stake<14 ? "经历重复或代价低" : life.Power.LastScore+" / "+life.Power.Threshold);
                trace.Add("触动|"+Day+"|"+audit+" · 共鸣 "+fit+"，情感 "+bond+"，代价 "+stake+"，近似经历 "+repeated);
                if(!changed) continue;
                string kind=life.Power.Resolved ? "释怀" : life.Power.Declined ? "放弃觉醒" : "觉醒";
                Log(kind,a.Name+" · "+powers[Motif(a)]+" · "+(guarded ? "执守" : "接纳")+" · "+e.Text,a);
            }
            life.Today.Clear();
            if(Day==7) life.Power.Close();
        }
    }
}
