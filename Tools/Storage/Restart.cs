using System;
using System.IO;
using ProjectException;

static class Restart
{
    static void Require(bool ok,string message)
    {
        if(!ok) throw new Exception(message);
    }
    static void Disk()
    {
        var s=new GameSession(ScheduleMode.Station);
        string first=s.Save();
        SessionFiles.Write("slot",s);
        s.Advance(GameSession.Opening);
        SessionFiles.Write("slot",s);
        Require(SessionFiles.Read("slot.bak").Save()==first,"backup");
        Require(SessionFiles.Read("slot").Save()==s.Save(),"primary");
        File.WriteAllText("slot","damaged");
        try { SessionFiles.Write("slot",s); throw new Exception("overwrite"); }
        catch(FormatException) {}
        Require(File.ReadAllText("slot")=="damaged" && SessionFiles.Read("slot.bak").Save()==first &&
            Directory.GetFiles(".","*.tmp").Length==0,"failed write");
    }
    static int TrainRestart(bool write)
    {
        var profiles=File.ReadAllText(Path.Combine(Environment.GetEnvironmentVariable("EXCEPTION_VOICES"),"..","NanHuiV1.txt"));
        int n=0;
        foreach(bool play in new[]{false,true})
        {
            var s=GameSession.LastTrain(profiles);
            for(int round=1;round<=3;round++)
            {
                if(round>1) s=s.NextRound();
                for(int t=0;t<=18;t++)
                {
                    string file="train-"+round+"-"+play+"-"+t;
                    s.Advance(t);
                    if(play && t==0) Require(s.Submit(1,s.Revision,SessionAction.TravelToDistrict),file);
                    if(play && t>=3 && t<=8)
                    {
                        var moves=new[]{TrainMove.Ticket,TrainMove.Enter,TrainMove.Read,TrainMove.Tape,TrainMove.East,TrainMove.SignTunnel};
                        Require(s.Submit(10+t,s.Revision,SessionAction.Field,moves[t-3].ToString()),file);
                    }
                    if(play && t==16 && s.Train.Platform=="西")
                        Require(s.Submit(10+t,s.Revision,SessionAction.Field,"ReplayEast"),file);
                    if(write) SessionFiles.Write(file,s);
                    else
                    {
                        var resumed=SessionFiles.Read(file);
                        Require(resumed.Save()==s.Save(),file);
                        s=resumed;
                    }
                    n++;
                }
                s.Advance(GameSession.End);
            }
        }
        return n;
    }
    static int Main(string[] args)
    {
        try
        {
            bool write=args[0]=="write";
            if(write) Disk();
            int count=TrainRestart(write);
            foreach(ScheduleMode mode in Enum.GetValues(typeof(ScheduleMode)))
            foreach(bool canon in new[]{false,true})
            foreach(bool act in new[]{false,true})
            {
                if(canon && mode==ScheduleMode.Station) continue;
                var profile=canon ? File.ReadAllText(Path.Combine(Environment.GetEnvironmentVariable("EXCEPTION_VOICES"),"..","NanHuiV1.txt")) : null;
                var s=new GameSession(mode,profile);
                int t=GameSession.Opening;
                for(int r=1;r<=12;r++)
                {
                    if(r>1) s=s.NextRound();
                    foreach(int time in new[]{0,t,t+3,t+6,t+7,t+8,t+10,2880,4320,5760,7200,8640,10080})
                    {
                        if(write) s.Advance(time);
                        else while(s.Minute<time) s.Advance(s.Minute+1);
                        string path=(canon?"canon":"")+mode+"-"+act+"-"+r+"-"+time;
                        if(act)
                        {
                            if(time==t) Require(s.Submit(1,s.Revision,SessionAction.RequestAudit),path);
                            if(time==t+3 && r%2==0) Require(s.Submit(2,s.Revision,SessionAction.CancelAudit),path);
                            if(time==t+6 && r%2==1) Require(s.Submit(2,s.Revision,SessionAction.RelayReceipt),path);
                            if(time==t+7) Require(s.Submit(3,s.Revision,SessionAction.TravelToDistrict),path);
                            if(time==t+10 && canon) Require(s.AssistCitizen(4,s.Revision,"gu"),path);
                            if(time==t+10 && !canon) Require(s.Submit(4,s.Revision,SessionAction.Assist,"lu")==(mode==ScheduleMode.District),path);
                        }
                        bool checkpoint=time==t+3 || time==t+8 || time==4320 || time==10080;
                        if(write)
                        {
                            if(checkpoint) SessionFiles.Write(path,s);
                            else File.WriteAllText(path,s.Save());
                        }
                        else
                        {
                            string live=s.Save(), expected=File.ReadAllText(path);
                            if(live!=expected || s.Round!=r)
                            {
                                byte[] a=Convert.FromBase64String(live.Split('|')[3]), b=Convert.FromBase64String(expected.Split('|')[3]);
                                int n=0;
                                while(n<a.Length && n<b.Length && a[n]==b[n]) n++;
                                throw new Exception(path+" round "+s.Round+" first difference "+n+" sizes "+a.Length+"/"+b.Length);
                            }
                            if(checkpoint) s=SessionFiles.Read(path);
                        }
                        count++;
                    }
                }
            }
            Console.WriteLine(args[0]+" OK "+count);
            return 0;
        }
        catch(Exception e) { Console.Error.WriteLine(e); return 1; }
    }
}
