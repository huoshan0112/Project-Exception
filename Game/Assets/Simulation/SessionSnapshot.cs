using System;
using System.IO;
using System.Text;
using System.Linq;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.Serialization;
using System.Security.Cryptography;

namespace ProjectException
{
    [AttributeUsage(AttributeTargets.Field)]
    internal sealed class SinceR4Attribute : Attribute {}
    [AttributeUsage(AttributeTargets.Field)]
    internal sealed class SinceR45Attribute : Attribute {}

    [AttributeUsage(AttributeTargets.Field)]
    internal sealed class SinceR47Attribute : Attribute {}

    [AttributeUsage(AttributeTargets.Field)]
    internal sealed class SinceFieldAttribute : Attribute {}

    public sealed partial class GameSession
    {
        // Closed graph format. No input type names, assembly loading, callbacks or polymorphic construction.
        // Bump version on any change of field layout, action semantics or static story data.
        const string LegacyHeader="world-1|r3.4-a|";
        const string R4Header="world-1|r4-a|";
        const string R45Header="world-1|r45-a|";
        const string FieldHeader="world-1|field1|";
        const string Header="world-1|r47-a|";
        const int MaxBytes=16*1024*1024;
        static readonly Encoding Utf=new UTF8Encoding(false,true);
        sealed class Graph
        {
            readonly BinaryWriter output;
            readonly BinaryReader input;
            readonly Dictionary<object,int> ids=new Dictionary<object,int>();
            readonly List<object> objects=new List<object>();
            readonly Type scheduleType;
            readonly Dictionary<Type,FieldInfo[]> layouts=new Dictionary<Type,FieldInfo[]>();
            int budget=2000000;
            readonly int version;
            internal Graph(BinaryWriter writer,BinaryReader reader,ScheduleMode mode,int previous)
            {
                output=writer; input=reader; version=previous;
                scheduleType=mode==ScheduleMode.District?typeof(DistrictSchedule):typeof(StationSchedule);
            }
            int Int(int n)
            {
                if(input!=null) return input.ReadInt32();
                output.Write(n); return n;
            }
            object Value(Type t,object value,int depth)
            {
                bool load=input!=null;
                if(depth>256 || --budget<0) throw new FormatException("snapshot budget");
                if(t==typeof(int)) return Int(load?0:(int)value);
                if(t==typeof(uint))
                {
                    if(load) return input.ReadUInt32();
                    output.Write((uint)value); return value;
                }
                if(t==typeof(bool))
                {
                    if(load) return input.ReadBoolean();
                    output.Write((bool)value); return value;
                }
                if(t.IsEnum)
                {
                    int n=Int(load?0:Convert.ToInt32(value));
                    if(!Enum.IsDefined(t,n)) throw new FormatException("enum "+t.Name+" "+n);
                    return Enum.ToObject(t,n);
                }
                if(t==typeof(string))
                {
                    if(!load)
                    {
                        if(value==null) { Int(-1); return null; }
                        var bytes=Utf.GetBytes((string)value);
                        Int(bytes.Length); output.Write(bytes); return value;
                    }
                    int size=Int(0);
                    if(size==-1) return null;
                    if(size<0 || size>input.BaseStream.Length-input.BaseStream.Position) throw new FormatException("text size");
                    return Utf.GetString(input.ReadBytes(size));
                }
                if(t==typeof(ISchedule)) t=scheduleType;
                if(load)
                {
                    int id=Int(0);
                    if(id==0) return null;
                    if(id==-2 && t.IsArray) return Array.CreateInstance(t.GetElementType(),0);
                    if(id!=-1)
                    {
                        if(id<1 || id>objects.Count || !t.IsInstanceOfType(objects[id-1]))
                            throw new FormatException("reference");
                        return objects[id-1];
                    }
                }
                else
                {
                    if(value==null) { Int(0); return null; }
                    // Mono may share empty LINQ arrays across rounds. No mutable slots or identity semantics.
                    if(t.IsArray && ((Array)value).Length==0) { Int(-2); return null; }
                    int id;
                    if(ids.TryGetValue(value,out id)) { Int(id); return value; }
                    if(!t.IsInstanceOfType(value)) throw new InvalidOperationException(t.FullName);
                    ids.Add(value,ids.Count+1); Int(-1);
                }
                var def=t.IsGenericType?t.GetGenericTypeDefinition():null;
                if(t.IsArray || def==typeof(List<>) || def==typeof(Dictionary<,>) ||
                   def==typeof(HashSet<>) || def==typeof(SortedSet<>) || def==typeof(IList<>))
                {
                    var args=t.GetGenericArguments();
                    var element=t.IsArray?t.GetElementType():args[0];
                    bool map=def==typeof(Dictionary<,>);
                    bool array=t.IsArray || def==typeof(IList<>);
                    int n=Int(load?0:((IEnumerable)value).Cast<object>().Count());
                    if(n<0 || n>budget || n>200000) throw new FormatException("collection");
                    if(!load)
                    {
                        if(map)
                        {
                            foreach(DictionaryEntry pair in (IDictionary)value)
                            {
                                Value(element,pair.Key,depth+1);
                                Value(args[1],pair.Value,depth+1);
                            }
                        }
                        else foreach(var item in (IEnumerable)value) Value(element,item,depth+1);
                        return value;
                    }
                    var target=array?Array.CreateInstance(element,n):Activator.CreateInstance(t);
                    object result=def==typeof(IList<>)?
                        Activator.CreateInstance(typeof(System.Collections.ObjectModel.ReadOnlyCollection<>).MakeGenericType(element),new object[]{target}):target;
                    objects.Add(result);
                    MethodInfo add=map || array || target is IList?null:t.GetMethod("Add",new[]{element});
                    for(int i=0;i<n;i++)
                    {
                        object item=Value(element,null,depth+1);
                        if(map) ((IDictionary)target).Add(item,Value(args[1],null,depth+1));
                        else if(array) ((Array)target).SetValue(item,i);
                        else if(target is IList) ((IList)target).Add(item);
                        else if(!(bool)add.Invoke(target,new[]{item})) throw new FormatException("duplicate element");
                    }
                    return result;
                }
                if(!t.IsSealed || t.Assembly!=typeof(GameSession).Assembly || t.Namespace!="ProjectException" ||
                    t.BaseType!=typeof(object)) throw new NotSupportedException(t.FullName);
                if(load)
                {
                    value=FormatterServices.GetUninitializedObject(t);
                    objects.Add(value);
                }
                FieldInfo[] fields;
                if(!layouts.TryGetValue(t,out fields))
                {
                    fields=t.GetFields(BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic)
                        .Where(x=>version>=4 || !x.IsDefined(typeof(SinceR4Attribute),false))
                        .Where(x=>version>=7 || !x.IsDefined(typeof(SinceFieldAttribute),false))
                        .Where(x=>version>=6 || !x.IsDefined(typeof(SinceR47Attribute),false))
                        .Where(x=>version>=5 || !x.IsDefined(typeof(SinceR45Attribute),false))
                        .OrderBy(x=>x.Name,StringComparer.Ordinal).ToArray();
                    layouts.Add(t,fields);
                }
                foreach(var field in fields)
                {
                    var child=Value(field.FieldType,load?null:field.GetValue(value),depth+1);
                    if(load) field.SetValue(value,child);
                }
                return value;
            }
            internal GameSession Root(GameSession s) { return (GameSession)Value(typeof(GameSession),s,0); }
        }

        static string Checksum(byte[] bytes)
        {
            using(var sha=SHA256.Create()) return Convert.ToBase64String(sha.ComputeHash(bytes));
        }
        public string Save() { return Encode(train==null?6:7); }
        string Encode(int version)
        {
            using(var buffer=new MemoryStream())
            using(var writer=new BinaryWriter(buffer,Utf))
            {
                writer.Write((int)mode);
                new Graph(writer,null,mode,version).Root(this);
                if(buffer.Length>MaxBytes) throw new InvalidOperationException("snapshot too large");
                var bytes=buffer.ToArray();
                return (version==3?LegacyHeader:version==4?R4Header:version==5?R45Header:version==7?FieldHeader:Header)+Checksum(bytes)+"|"+Convert.ToBase64String(bytes);
            }
        }
        public static GameSession Load(string data)
        {
            if(data!=null && data.StartsWith(Format+"|",StringComparison.Ordinal)) return ImportReplay(data);
            bool legacy=data!=null && data.StartsWith(LegacyHeader,StringComparison.Ordinal);
            int version=legacy ? 3 : data!=null && data.StartsWith(R4Header,StringComparison.Ordinal) ? 4 :
                data!=null && data.StartsWith(R45Header,StringComparison.Ordinal) ? 5 :
                data!=null && data.StartsWith(FieldHeader,StringComparison.Ordinal) ? 7 : 6;
            var header=legacy?LegacyHeader:version==4?R4Header:version==5?R45Header:version==7?FieldHeader:Header;
            if(data==null || data.Length>MaxBytes*2 || !data.StartsWith(header,StringComparison.Ordinal))
                throw new FormatException("unsupported snapshot");
            int pos=header.Length+44;
            if(data.Length<=pos || data[pos]!='|') throw new FormatException("header");
            var bytes=Convert.FromBase64String(data.Substring(pos+1));
            if(bytes.Length>MaxBytes || Checksum(bytes)!=data.Substring(header.Length,44)) throw new FormatException("damaged snapshot");
            using(var input=new BinaryReader(new MemoryStream(bytes),Utf))
            {
                try
                {
                    var mode=(ScheduleMode)input.ReadInt32();
                    if(!Enum.IsDefined(typeof(ScheduleMode),mode)) throw new FormatException("mode");
                    var s=new Graph(null,input,mode,version).Root(null);
                    if(s==null || s.mode!=mode || input.BaseStream.Position!=bytes.Length ||
                       s.Minute<0 || s.Minute>End || s.SettledDays!=s.Minute/Midnight ||
                       s.ferry.Minute!=Math.Min(30,Math.Max(0,s.Minute-Opening)) ||
                       s.journal.Count!=s.accepted.Count || s.Encode(version)!=data)
                        throw new FormatException("inconsistent snapshot");
                    var week=mode==ScheduleMode.Station ? ((StationSchedule)s.schedule).week :
                        ((DistrictSchedule)s.schedule).week.PersonalWorld;
                    week.CheckIdentity(legacy,version<5);
                    if(version==7 && (mode!=ScheduleMode.District || s.train==null ||
                        (s.train.Inside && (s.Moving || !s.district)) || !s.train.Valid(s.Minute,week)))
                        throw new FormatException("invalid field");
                    return s;
                }
                catch(EndOfStreamException ex) { throw new FormatException("truncated",ex); }
                catch(NullReferenceException ex) { throw new FormatException("missing state",ex); }
                catch(ArgumentException ex) { throw new FormatException("invalid field",ex); }
            }
        }
    }
}
