using System;
using System.Linq;
using System.Diagnostics;
using System.Security.Cryptography;
using System.Text;
using ProjectException;
class Probe {
 static void Main(string[] args){
  Console.OutputEncoding=new UTF8Encoding(false);
  CivicWeek.Frozen=args.Contains("frozen");
  CivicWeek.OldGrowth=args.Contains("r4");
  int errors=0,undated=0,calendar=0;
  Console.WriteLine("mode,round,accepted,bad,awake,mem,won,seats,feint,fooled,verify,pacts,transfer,ritual,variant,change,daywork,ms,hash,aims");
  var names=VoiceBook.Cast;
  foreach(string mode in new[]{"idle","repeat","seat","random","noBait","noForecast","noPact","noRitual","noAdapt"}.Concat(Enumerable.Range(0,32).Select(x=>"mask"+x))){
   var r=new Random(344);var s=CivicWeek.Campaign.Intrigue(mode!="noBait",mode!="noForecast",mode!="noPact",mode!="noRitual",mode!="noAdapt");
   bool mask=mode.StartsWith("mask");
   if(mask){int f=int.Parse(mode.Substring(4));s=CivicWeek.Campaign.Intrigue((f&1)>0,(f&2)>0,(f&4)>0,(f&8)>0,(f&16)>0);}
   for(int i=1;i<=(mask?20:int.Parse(args[0]));i++){
    var t=Stopwatch.StartNew();s.Begin();int accepted=0,bad=0,seats=3;
    while(s.Day<7){
     int act=mode=="seat"?1:mode=="random"||mask?r.Next(7):0;string id=names[r.Next(names.Count)];
     bool ok=false;
     switch(act){
      case 1:ok=s.Supply("车位");break;
      case 2:ok=s.ReleaseRecord(id);break;
      case 3:ok=s.Assist(id,true);break;
      case 4:ok=s.Protect(id);break;
      case 5:ok=s.Warn(id);break;
      case 6:foreach(var n in s.Notices())if(s.ShowRegister(n.Sender,n.Recipient,n.Sent)){ok=true;break;}break;
     }
     if(ok){accepted++;if(act==1)seats++;}
     s.NextDay();string fault=s.Explain();
     if(seats!=s.SeatCount+s.Remaining("车位"))fault+=" seats";
     if(mode=="idle" && i==2 && s.Day==3)foreach(var a in s.Trace.Where(x=>x.Contains("同一时段")||x.Contains("共享时段")))Console.Error.WriteLine("trace "+a);
     if(fault.Contains("calendar"))calendar++;
     undated+=fault.Split(new[]{"undated/"},StringSplitOptions.None).Length-1;
     if(fault!=""){bad++;errors++;Console.Error.WriteLine(mode+" R"+i+" D"+s.Day+" "+fault);}
    }
    t.Stop();
    string hash=BitConverter.ToString(SHA256.Create().ComputeHash(Encoding.UTF8.GetBytes(string.Join("\n",s.Trace)))).Replace("-","");
    Console.WriteLine(string.Join(",",mode,i,accepted,bad,names.Count(s.Awake),names.Sum(id=>s.Memories(id)),s.Won,s.SeatCount,s.Feints,s.Fooled,s.Verified,s.Coalitions,s.Transfers,s.Rituals,s.Variants,s.Switched,s.Completed,t.ElapsedMilliseconds,hash,string.Join("/",names.Select(s.Aim))));
    var next=s.Return();foreach(var id in names)if((next.Memories(id)>0)!=s.Awake(id))throw new Exception("gate "+mode+" "+i+" "+id);
    s=next;
   }
  }
  bool baseline=args.Contains("old");
  Console.Error.WriteLine("days={0} undated={1} calendar={2}",errors,undated,calendar);
  if(errors!=(baseline?383:0)||undated!=(baseline?251:0)||calendar!=(baseline?165:0)) Environment.ExitCode=1;
 }
}


namespace ProjectException {
 public sealed partial class CivicWeek {
  public sealed partial class Campaign {
   internal string Explain(){
    var reasons="";
    // Frozen Chinese display is an oracle only in this migration test, never in gameplay.
    foreach(var a in w.cast)
    foreach(var b in w.cast.Where(x=>x!=a))
    {
        foreach(var k in new[]{ExchangeKind.Confront, ExchangeKind.DeadlineChallenge,
            ExchangeKind.Protest, ExchangeKind.EmptyFiling})
        {
            bool outgoing=k==ExchangeKind.Confront || k==ExchangeKind.DeadlineChallenge;
            var source=outgoing?a:b;
            var target=outgoing?b:a;
            string label=k==ExchangeKind.Confront?"对质":k==ExchangeKind.DeadlineChallenge?"质问请托期限":
                k==ExchangeKind.Protest?"异议":"空单";
            string fragment=source.Name+" → "+target.Name+" · "+label;
            if(a.Previous.Any(line=>line.Contains(fragment))!=w.Recalls(a,source,target,k))
                throw new Exception("migration mismatch "+Round+"/"+Day+"/"+a.Id+"/"+b.Id+"/"+k);
        }
    }
    if(!SafeContest())reasons+=" contest";
    if(!Balanced())reasons+=" stock";
    if(!ValidUse())reasons+=" use joint="+joint.Count+" wrong="+spent.Count(x=>!w.Eligible(x.Id))+" empty="+scrutiny.Count(x=>w.Find(x.Split('/')[0]).Previous.Count==0);
    if(Fooled+ChallengesMade+Remaining("封条")!=2)reasons+=" seals";
    foreach(var l in joint) if(l.Value.Served && l.Value.Slot!=Day) reasons+=" undated/"+l.Value.To.Id+"/"+l.Value.Slot;
    if(!Consistent()){
      reasons+=" calendar";
      foreach(var a in w.cast.Where(a=>!(a.Done>=0 && a.Left>=0 && stored[a]>=0 && stored[a]<=a.Goal.Total-Math.Max(a.Done,a.Goal.Gate) && (a.Preparing || stored[a]==0))))reasons+=" inventory/"+a.Id;
      foreach(var l in letters.Where(l=>!l.Closed && (l.Slot<=Day || l.Slot>7)))reasons+=" due/"+l.To.Id;
      foreach(var g in letters.Where(l=>l.Served||!l.Closed).GroupBy(l=>new {l.To,l.Slot}).Where(g=>g.Count()>1))reasons+=" collision/"+g.Key.To.Id+"/"+g.Key.Slot+"/"+string.Join("+",g.Select(l=>l.Sender.Id+"."+l.Served+"."+l.Closed));
    }
    return reasons;
   }
  }
 }
}

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        internal static bool OldGrowth;
        partial void CompareR4(ref bool old) { old=OldGrowth; }
        internal static bool Frozen;
        partial void HistoricalComparison(ref bool frozen) { frozen=Frozen; }
    }
}
