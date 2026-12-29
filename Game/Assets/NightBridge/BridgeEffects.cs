using UnityEngine;
using ProjectException;

namespace NightBridge
{
    public sealed partial class NightBridgeLab
    {
        float castTime=-10;
        Transform exchange,lifeLink,selection;
        readonly Transform[] gates=new Transform[2], halos=new Transform[2], cracks=new Transform[2];
        readonly Transform[] arc=new Transform[18];
        readonly Transform[] timeHands=new Transform[2];
        readonly Ticket[] contacts=new Ticket[2];

        Transform Ring(Transform parent,string hex,int count,float radius,float width)
        {
            var ring=Pivot(parent,"Orbit",Vector3.zero);
            for(int i=0;i<count;i++)
            {
                var angle=Quaternion.Euler(0,0,360f*i/count);
                var seg=Shape("Tick",PrimitiveType.Cube,angle*Vector3.up*radius,
                    new Vector3(5.7f*radius/count,width,width),hex,false,ring);
                seg.localRotation=angle;
            }
            return ring;
        }

        void MakeEffects()
        {
            exchange=Pivot(transform,"Spatial fold",Vector3.zero);
            lifeLink=Pivot(transform,"Pulse",Vector3.zero);
            selection=Ring(transform,"FFE4A6",20,.52f,.024f);
            for(int i=0;i<arc.Length;i++)
                arc[i]=Shape("Pulse",PrimitiveType.Sphere,Vector3.zero,Vector3.one*.07f,"FFE4A6",false,lifeLink);
            for(int i=0;i<2;i++)
            {
                gates[i]=Ring(exchange,"91FFF9",28,1,.045f);
                gates[i].position=new Vector3(i==0?-2.2f:2.2f,1.05f,0);
                halos[i]=Ring(balls[i],"FFE4A6",16,.88f,.065f);
                timeHands[i]=Shape("Hand",PrimitiveType.Cube,new Vector3(0,.46f,0),
                    new Vector3(.07f,.78f,.06f),"FFE4A6",false,halos[i]);
                cracks[i]=Pivot(transform,"Fracture",Vector3.zero);
                for(int k=0;k<4;k++)
                {
                    float a=(k*90+i*25)*Mathf.Deg2Rad;
                    Vector3 dir=new Vector3(Mathf.Cos(a),Mathf.Sin(a),0);
                    var pos=dir*.23f;
                    for(int j=0;j<3;j++)
                    {
                        var next=pos+Quaternion.Euler(0,0,j%2==0?31:-38)*dir*(.17f+.04f*j);
                        Beam(cracks[i],pos,next,.025f,"FFE4A6");
                        pos=next;
                    }
                }
            }
        }

        void Beam(Transform parent,Vector3 start,Vector3 finish,float width,string tint)
        {
            Vector3 span=finish-start;
            Shape("Beam",PrimitiveType.Cube,(start+finish)/2,new Vector3(width,width,span.magnitude),
                tint,false,parent).localRotation=Quaternion.LookRotation(span,Mathf.Abs(span.normalized.y)>.99f?Vector3.right:Vector3.up);
        }

        void ShowEffects(float age)
        {
            CrewResponse(age);
            exchange.gameObject.SetActive(effectiveAction==1 && age<.9f);
            lifeLink.gameObject.SetActive(effectiveAction==2 && age<.9f);
            if(lifeLink.gameObject.activeSelf)
                for(int i=0;i<arc.Length;i++)
                {
                    float u=(i/(float)arc.Length+age)%1;
                    arc[i].position=Vector3.Lerp(courier.position,guard.position,u)+Vector3.up*(1.25f+Mathf.Sin(u*Mathf.PI));
                }
            for(int i=0;i<2;i++)
            {
                float sign=i==0?1:-1;
                if(exchange.gameObject.activeSelf)
                {
                    float t=age/.9f;
                    gates[i].localScale=new Vector3((1-t)*.92f,1+Mathf.Sin(t*Mathf.PI)*.8f,1);
                    gates[i].localRotation=Quaternion.Euler(0,sign*50*t,sign*100*t);
                }
                var ball=contacts[i];
                bool stalled=ball.Due>1 && view.Session.Step<ball.Due;
                halos[i].gameObject.SetActive(stalled);
                if(stalled)
                {
                    halos[i].rotation=eye.transform.rotation*Quaternion.Euler(0,0,-30*(ball.Due-view.Session.Step));
                    timeHands[i].localScale=new Vector3(.07f,.78f,.06f);
                }
                bool locked=ball.State==Phase.Locked;
                bool fracture=locked && view.Session.Step>=ball.Deadline+3;
                bool burst=(ball.State==Phase.Hit || ball.State==Phase.Miss) &&
                    view.Session.Step==ball.Deadline+6 && age<.65f;
                cracks[i].gameObject.SetActive(fracture || burst);
                cracks[i].position=balls[i].position;
                cracks[i].rotation=eye.transform.rotation;
                cracks[i].localScale=Vector3.one*(burst?1+age*2:.64f);
            }
            Transform mark=view.Index==1?crate:view.Index==2?courier:view.Index==3?balls[0]:
                view.Index==4?balls[1]:view.Index>=5?guard:focus;
            selection.gameObject.SetActive(mark && mark.gameObject.activeSelf && !view.Session.End);
            if(mark)
            {
                selection.position=AimPoint(mark);
                selection.rotation=eye.transform.rotation;
                selection.localScale=Vector3.one*((mark==balls[0]||mark==balls[1])?.65f:1.35f);
            }
        }
    }
}
