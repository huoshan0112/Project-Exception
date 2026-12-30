using System;
using System.IO;
using System.Text;

namespace ProjectException
{
    // Explicit local file boundary. No startup scan, automatic migration or silent rollback.
    public static class SessionFiles
    {
        const int MaxFile=32*1024*1024;
        public static GameSession Read(string path)
        {
            using(var file=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.Read))
            {
                if(file.Length>MaxFile) throw new FormatException("oversize save");
                using(var reader=new StreamReader(file,new UTF8Encoding(false,true),false))
                    return GameSession.Load(reader.ReadToEnd());
            }
        }

        public static void Write(string path,GameSession state)
        {
            if(state==null) throw new ArgumentNullException("state");
            string final=Path.GetFullPath(path);
            string temp=final+"."+Guid.NewGuid().ToString("N")+".tmp";
            string save=state.Save();
            bool created=false;
            try
            {
                using(var file=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None))
                {
                    created=true;
                    var bytes=Encoding.UTF8.GetBytes(save);
                    file.Write(bytes,0,bytes.Length);
                    file.Flush(true);
                }
                if(Read(temp).Save()!=save) throw new IOException("verification failed");
                if(File.Exists(final))
                {
                    Read(final); // refuse overwriting a damaged or incompatible slot
                    File.Replace(temp,final,final+".bak");
                }
                else File.Move(temp,final);
            }
            finally { if(created && File.Exists(temp)) File.Delete(temp); }
        }
    }
}
