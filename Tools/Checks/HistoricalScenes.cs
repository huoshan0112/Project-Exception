using System;
using System.Linq;

namespace ProjectException
{
    public sealed partial class Concourse
    {
        internal Concourse HistoricalNext(params string[] anchors)
        {
            if(Minute!=9 || anchors.Any(id=>!team.ContainsKey(id))) throw new InvalidOperationException();
            var next=new Concourse(team.Keys,this,anchors);
            if(coordinating) next.Organize(initialCrowd);
            return next;
        }
    }

    public sealed partial class FerryScene
    {
        internal FerryScene HistoricalNext(bool clerk,bool driver)
        {
            if(gate.Minute!=30) throw new InvalidOperationException();
            return new FerryScene(reliefConsent,round+1,clerk?Clerk:null,driver?Driver:null);
        }
    }
}
