using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class CivicWeek
    {
        void Account(Citizen a,Citizen b)
        {
            var t=Link(a,b);
            if(t.Asked) return;
            t.Asked=true;
            var listener=Link(b,a);
            if(listener.Caught && listener.HeardClaim && b.Temper.Candor>=70)
            {
                Log("追问",b.Name+"向"+a.Name+"重提那句从不缺席的保证，要求给个解释",a,b);
                t.Revealed++;
                if(!t.Lied)
                {
                    Log("断片",a.Name+"找不到这段交谈的记忆，无法替过去的自己解释",a);
                    return;
                }
            }
            if(t.Lied && ((Changed(a) && lives[a].Repair) || t.Revealed*20+t.Guilt>a.Temper.Candor))
            {
                Log("改口",a.Name+"向"+b.Name+"承认，自己过去并非每次都到场",a,b);
                if(listener.HeardClaim)
                {
                    Expose(a,b);
                    listener.HeardClaim=false;
                    listener.Respect+=5;
                }
                if(natural) Scene(a,b,TurningPoint.Truth,29,true,false,"承认自己隐瞒过失约");
                t.Lied=false;
                return;
            }
            if(!t.Lied && (t.Revealed>0 || a.Temper.Candor>=60 || !t.Missed || (Changed(a) && lives[a].Repair))) return;
            Log(t.Lied ? "圆谎" : "掩饰",a.Name+"为争取"+b.Name+"的班，决定隐瞒一次缺席",a);
            Log("说辞",a.Name+"对"+b.Name+"说，过去答应你的班我一次也没缺过",a,b);
            if(natural) Scene(a,b,TurningPoint.Truth,24,true,true,"明知自己缺席过，仍然保证从未失约");
            t.Lied=listener.HeardClaim=true;
            // A listener may remember being stood up, but cannot inspect the speaker.
            if(listener.SawMiss) Expose(a,b);
        }
        void Expose(Citizen speaker,Citizen listener)
        {
            var t=Link(listener,speaker);
            if(t.Caught) return;
            t.Caught=true; t.Strain+=12; t.Fear+=8;
            Log("识破",listener.Name+"发现"+speaker.Name+"前后的说法或实际行为不一致，今后会降低接邀意愿",listener);
        }
        // Narrow scheduling analogues only. No new evidence or permissions.
        void Qualify(Shift bid)
        {
            var a=bid.Worker; var b=bid.Host;
            if(!Changed(a) || bid.Score<0 || (!CanUse(a) && !Has(a,Reflex.Handoff))) return;
            var t=Link(a,b);
            bool repair=lives[a].Repair;
            string why=null;
            if(Has(a,Reflex.Consent) && bid.Return && !t.Recognized && !repair)
            {
                bid.Score=-1;
                why="前提 · 未重新核对旧事，放弃这笔换班";
            }
            if(Has(a,Reflex.Edit) && t.Caught && !repair)
            {
                bid.Score=-1;
                why="旁观 · 为保留见证资格，退出这次交易";
            }
            if(Has(a,Reflex.Witness) && !bid.Return && t.Attachment>0)
            {
                bid.Score+=repair ? 8 : -15;
                why="先后 · 对已就绪的熟人请求"+(repair ? "提高" : "降低")+"排序";
            }
            if(Has(a,Reflex.Recount) && bid.Return && t.Recognized)
            {
                int net=debts.Count(d=>d.Host==a && d.Due==bid.Due)
                    -debts.Count(d=>d.Worker==a && d.Due==bid.Due);
                bid.Score-=net<0 ? 6 : 12;
                why="清点 · 本人到期班次净流入 "+net+"，人数不能说明谁会来，保留余量";
            }
            if(Has(a,Reflex.Handoff) && t.Longing>0)
            {
                bid.Score+=repair ? 12 : -12;
                why="交班 · 重新衡量是否为对方留一班";
            }
            if(why!=null) Log("取舍",a.Name+"面对"+b.Name+" · "+why,a);
        }
    }
}
