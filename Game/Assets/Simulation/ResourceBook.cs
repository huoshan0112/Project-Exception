using System;
using System.Collections.Generic;
using System.Linq;

namespace ProjectException
{
    // Local to one location and one round. Dates are local to the owning schedule.
    internal sealed class ResourceBook
    {
        sealed class HoldRecord
        {
            internal readonly string Item,Owner;
            internal readonly int Start;
            internal HoldRecord(string item,string owner,int start)
            { Item=item; Owner=owner; Start=start; }
        }
        readonly string place;
        readonly Dictionary<string,int> available=new Dictionary<string,int>();
        readonly Dictionary<string,int> received=new Dictionary<string,int>();
        readonly Dictionary<string,HoldRecord> pending=new Dictionary<string,HoldRecord>();
        readonly Dictionary<string,HoldRecord> committed=new Dictionary<string,HoldRecord>();
        readonly HashSet<string> issued=new HashSet<string>();
        readonly List<string> entries=new List<string>();
        internal ResourceBook(string name) { place=name; }
        internal int this[string item] { get { return available[item]; } }
        internal bool ContainsKey(string item) { return item!=null && available.ContainsKey(item); }
        internal string History { get { return String.Join(";",entries); } }
        internal int Used(string item) { return committed.Values.Count(r=>r.Item==item); }
        internal void Open(string item,int count)
        {
            if(count<0) throw new ArgumentOutOfRangeException();
            available.Add(item,count); received.Add(item,count);
            entries.Add(place+"/open/"+item+"/"+count);
        }
        internal void Supply(string item,int date,string source)
        {
            if(date<0 || String.IsNullOrEmpty(source)) throw new ArgumentException();
            received[item]=checked(received[item]+1);
            available[item]++;
            entries.Add(place+"/"+date+"/add/"+source+"/"+item);
        }
        internal bool Hold(string item,string owner,string id,int date)
        {
            if(!ContainsKey(item) || available[item]<1 || date<0 || String.IsNullOrEmpty(owner) ||
                String.IsNullOrEmpty(id) || !issued.Add(id)) return false;
            available[item]--;
            pending.Add(id,new HoldRecord(item,owner,date));
            entries.Add(place+"/"+date+"/hold/"+id+"/"+owner+"/"+item);
            return true;
        }
        internal bool Finish(string id,string owner,int date,bool spend)
        {
            HoldRecord r;
            if(id==null || !pending.TryGetValue(id,out r) || r.Owner!=owner || date<r.Start) return false;
            pending.Remove(id);
            if(spend) committed.Add(id,r); else available[r.Item]++;
            entries.Add(place+"/"+date+(spend?"/use/":"/release/")+id);
            return true;
        }
        internal void Spend(string item,string owner,int date)
        {
            string id="use-"+entries.Count;
            if(!Hold(item,owner,id,date) || !Finish(id,owner,date,true))
                throw new InvalidOperationException("resource unavailable");
        }
        internal bool Balanced()
        {
            return available.All(k=>k.Value>=0 && received[k.Key]==k.Value+Used(k.Key)+
                pending.Values.Count(r=>r.Item==k.Key));
        }
    }
}
