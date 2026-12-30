using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        enum ExchangeKind { Other, Confront, DeadlineChallenge, Protest, EmptyFiling }

        // An immutable occurrence, not proof that a claim is true. Sequence is local to a round.
        sealed class Exchange
        {
            internal readonly int Round,Day,Sequence;
            internal readonly string Actor,Target;
            internal readonly ExchangeKind Kind;
            internal Exchange(int round,int day,int sequence,string actor,string target,ExchangeKind kind)
            {
                Round=round; Day=day; Sequence=sequence;
                Actor=actor; Target=target; Kind=kind;
            }
        }
        int exchangeSequence;
        void ObserveExchange(Citizen actor,Citizen target,ExchangeKind kind)
        {
            if(!natural) return;
            var e=new Exchange(actor.Mind.Round,Day,++exchangeSequence,actor.Id,target.Id,kind);
            minds[actor].Observed.Add(e);
            if(actor!=target) minds[target].Observed.Add(e);
        }
        bool Recalls(Citizen observer,Citizen actor,Citizen target,ExchangeKind kind)
        {
            // A sleeping chapter or an emotional fragment never supplies a full factual record.
            return natural && minds[observer].Open.Any(c=>c.Exchanges.Any(e=>
                e.Kind==kind && e.Actor==actor.Id && e.Target==target.Id));
        }

        sealed class Chapter
        {
            internal int Round, Chain;
            internal string[] Entries;
            internal Exchange[] Exchanges;
            internal Moment[] Scenes;
            [SinceR4] internal Evidence[] Statements;
            [SinceR4] internal MotiveView.Note[] Impressions;
        }
        sealed class Life
        {
            internal Awakening Power;
            internal readonly System.Collections.Generic.List<Exchange> Observed=new System.Collections.Generic.List<Exchange>();
            internal bool SawEnsemble;
            internal int Chain, Fatigue;
            [SinceR45] internal int LastRecall;
            internal readonly System.Collections.Generic.List<Chapter> Open=new System.Collections.Generic.List<Chapter>();
            internal readonly System.Collections.Generic.List<Chapter> Sleeping=new System.Collections.Generic.List<Chapter>();
            internal readonly System.Collections.Generic.List<Moment> Today=new System.Collections.Generic.List<Moment>();
            internal readonly System.Collections.Generic.List<Moment> Scenes=new System.Collections.Generic.List<Moment>();
            internal readonly System.Collections.Generic.HashSet<string> Echoes=new System.Collections.Generic.HashSet<string>();
        }
        bool natural;
        readonly System.Collections.Generic.Dictionary<Citizen,Life> minds=
            new System.Collections.Generic.Dictionary<Citizen,Life>();
        void StartLives()
        {
            natural=true;
            foreach(var a in cast) minds[a]=new Life { Power=new Awakening(!Has(a,Reflex.Handoff),false,false) };
        }
        bool KnownEnsemble(Citizen a,Citizen b) { return !natural || (a!=b && minds[a].SawEnsemble); }
        bool Guarded(Citizen a) { return natural && minds[a].Power.Form==AwakeningForm.Grasping; }
        bool CanUse(Citizen a) { return a.Story.Bio==null && !Away(a) && (!natural || minds[a].Power.Active); }

        void PassOn(Citizen a,CivicWeek next,Citizen c,bool keep)
        {
            var past=minds[a]; var fresh=next.minds[c];
            fresh.Sleeping.AddRange(past.Sleeping);
            fresh.Chain=past.Chain;
            fresh.LastRecall=past.LastRecall;
            if(keep)
            {
                fresh.Open.AddRange(past.Open);
                fresh.Open.Add(new Chapter { Round=a.Mind.Round, Chain=past.Chain,
                    Statements=a.Mind.Now.ToArray(), Impressions=views[a].Current(),
                    Exchanges=past.Observed.ToArray(), Entries=a.Diary.ToArray(),Scenes=past.Scenes.ToArray() });
                fresh.Fatigue=Math.Min(10,past.Fatigue+past.Scenes.Count(x=>x.Defensive));
                fresh.Echoes.UnionWith(past.Echoes);
                foreach(var part in fresh.Sleeping)
                    foreach(var m in part.Scenes.Where(x=>fresh.Echoes.Contains(x.Key))) c.Previous.Add(m.Text);
                foreach(var part in fresh.Open.OrderBy(x=>x.Round)) c.Previous.AddRange(part.Entries);
            }
            else
            {
                fresh.Chain++;
                fresh.Sleeping.AddRange(past.Open);
                foreach(var b in cast.Where(x=>x!=a))
                {
                    // No name, claim, trust, timer or factual memory is inferred from a hunch.
                    var t=Link(a,b);
                    int warmth=t.Gratitude+t.Attachment-t.Hurt-t.Fear;
                    next.Link(c,next.Find(b.Id)).Intuition=warmth>=30 ? 1 : warmth<=-20 ? -1 : 0;
                }
            }
            fresh.Power=past.Power.NextLife();
            next.RestorePerspective(c);
        }

        void RecallScene(Citizen a,Moment encounter,int strength)
        {
            var life=minds[a];
            if(strength<77 || life.Sleeping.Count==0) return;
            var chapter=life.Sleeping.OrderByDescending(x=>x.Round).FirstOrDefault(x=>
                x.Scenes.Any(m=>m.Other==encounter.Other && m.Theme==encounter.Theme));
            if(chapter==null) return;
            var scene=chapter.Scenes.First(m=>m.Other==encounter.Other && m.Theme==encounter.Theme);
            string depth;
            if(strength<90)
            {
                if(!life.Echoes.Add(scene.Key)) return;
                depth="片段";
                a.Previous.Add(scene.Text);
            }
            else
            {
                bool chain=strength>=96 && life.Sleeping.Count(x=>x.Chain==chapter.Chain)>1;
                depth=chain ? "连续经历" : "整轮";
                var recovered=life.Sleeping.Where(x=>x==chapter || (chain && x.Chain==chapter.Chain)).ToArray();
                foreach(var part in recovered)
                {
                    life.Sleeping.Remove(part);
                    life.Open.Add(part);
                }
                RestorePerspective(a);
                life.Echoes.RemoveWhere(key=>recovered.Any(part=>part.Scenes.Any(m=>m.Key==key)));
                a.Previous.Clear();
                foreach(var part in life.Open.OrderBy(x=>x.Round)) a.Previous.AddRange(part.Entries);
                foreach(var part in life.Sleeping)
                    foreach(var m in part.Scenes.Where(x=>life.Echoes.Contains(x.Key))) a.Previous.Add(m.Text);
            }
            var b=Find(encounter.Other);
            var t=Link(a,b);
            if(scene.Defensive) t.Fear+=5; else t.Gratitude+=5;
            if(strength>=90 && scene.Theme==TurningPoint.Abandonment && !scene.Chose) t.SawMiss=true;
            if(strength>=90 && scene.Theme==TurningPoint.Promise && scene.Defensive) t.Missed=true;
            life.LastRecall=(a.Mind.Round-1)*7+Day;
            Log("唤回",a.Name+" · "+b.Name+" · "+depth+" · 第 "+chapter.Round+" 轮 · "+scene.Text,a);
        }
    }
}
