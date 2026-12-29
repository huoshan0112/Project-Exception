using UnityEngine;

namespace NightBridge
{
    public sealed partial class NightBridgeLab
    {
        Transform courier,clock;
        Transform[] targets;
        readonly Transform[] hips=new Transform[2], arms=new Transform[2];
        Transform courierArm,clockArm,guardArm;
        float walking;

        Transform Pivot(Transform parent,string id,Vector3 position)
        {
            var joint=new GameObject(id).transform;
            joint.SetParent(parent,false);
            joint.localPosition=position;
            return joint;
        }

        Transform Person(string id,string coat)
        {
            var body=Pivot(transform,id,Vector3.zero);
            string trim=id=="Clock"?"91FFF9":"FFE4A6";
            for(int i=0;i<2;i++)
            {
                int side=i*2-1;
                var leg=Pivot(body,"Hip",new Vector3(.15f*side,.75f,0));
                var arm=Pivot(body,"Shoulder",new Vector3(.35f*side,1.36f,0));
                Shape("Leg",PrimitiveType.Capsule,new Vector3(0,-.33f,0),new Vector3(.22f,.35f,.24f),"1A2B40",false,leg);
                Shape("Boot",PrimitiveType.Cube,new Vector3(0,-.65f,.05f),new Vector3(.23f,.18f,.37f),"142132",false,leg);
                Shape("Sleeve",PrimitiveType.Capsule,new Vector3(0,-.28f,0),new Vector3(.17f,.34f,.20f),coat,false,arm);
                Shape("Glove",PrimitiveType.Cube,new Vector3(0,-.64f,0),new Vector3(.14f,.18f,.18f),"18293D",false,arm);
                if(id=="Observer") { hips[i]=leg; arms[i]=arm; }
                else if(i==1)
                {
                    if(id=="Clock") clockArm=arm;
                    if(id=="Courier") courierArm=arm;
                    if(id=="Guard") guardArm=arm;
                }
            }
            Shape("Coat",PrimitiveType.Cube,new Vector3(0,1.05f,0),new Vector3(.56f,.8f,.4f),coat,false,body);
            Shape("Reflector",PrimitiveType.Cube,new Vector3(0,1.22f,0),new Vector3(.58f,.075f,.42f),trim,false,body);
            Shape("Head",PrimitiveType.Sphere,new Vector3(0,1.66f,0),Vector3.one*.49f,"D8A077",false,body);
            Shape("Hair",PrimitiveType.Cube,new Vector3(0,1.68f,-.12f),new Vector3(.45f,.38f,.27f),"142034",false,body);
            Shape("Visor",PrimitiveType.Cube,new Vector3(0,1.69f,.21f),new Vector3(.41f,.085f,.06f),"152636",false,body);
            if(id=="Clock")
            {
                Shape("Hood",PrimitiveType.Sphere,new Vector3(0,1.76f,-.07f),new Vector3(.58f,.55f,.52f),coat,false,body);
                Shape("Dial",PrimitiveType.Cylinder,new Vector3(0,-.5f,.12f),new Vector3(.20f,.03f,.20f),trim,false,clockArm).localRotation=Quaternion.Euler(90,0,0);
            }
            else Shape("Cap",PrimitiveType.Cube,new Vector3(0,1.85f,.05f),new Vector3(.53f,.12f,.6f),"152636",false,body);
            if(id=="Courier")
            {
                Shape("Belt",PrimitiveType.Cube,new Vector3(0,1.06f,.22f),new Vector3(.11f,.86f,.05f),"402D36",false,body).localRotation=Quaternion.Euler(0,0,34);
                Shape("Satchel",PrimitiveType.Cube,new Vector3(.25f,.83f,.22f),new Vector3(.36f,.31f,.23f),"B66333",false,body);
            }
            return body;
        }

        void AssembleCrew()
        {
            courier=Person("Courier","A03343");
            clock=Person("Clock","4F59AD");
            courier.position=new Vector3(-(float)BridgeView.CrewX,0,(float)BridgeView.CrewZ);
            clock.position=new Vector3((float)BridgeView.CrewX,0,(float)BridgeView.CrewZ);
            targets=new[]{guard,crate,courier,clock,balls[0],balls[1]};
        }

        void AnimateWalk(Vector3 delta)
        {
            walking=Mathf.MoveTowards(walking,delta.sqrMagnitude>.000001f?1:0,Time.deltaTime*9);
            stride+=delta.magnitude*3.6f;
            float swing=Mathf.Sin(stride)*32*walking;
            for(int i=0;i<2;i++)
            {
                hips[i].localRotation=Quaternion.Euler(swing,0,0);
                arms[i].localRotation=Quaternion.Euler(-swing*.77f,0,0);
                swing=-swing;
            }
        }

        void Face(Transform actor,Vector3 point)
        {
            Vector3 dir=point-actor.position; dir.y=0;
            if(dir.sqrMagnitude>.0001f)
                actor.rotation=Quaternion.RotateTowards(actor.rotation,Quaternion.LookRotation(dir),checking?360:Time.deltaTime*180);
        }

        void CrewResponse(float age)
        {
            bool swap=effectiveAction==1 || effectiveAction==2;
            bool delay=effectiveAction==3 || effectiveAction==4;
            Face(courier,age<1.1f && swap ? guard.position : observer.position);
            Face(clock,age<1.1f && delay ? balls[effectiveAction-3].position : observer.position);
            Face(guard,age<1.1f && swap ? courier.position : observer.position);
            courierArm.localRotation=Quaternion.Euler(age<.85f && swap?-92:0,0,0);
            clockArm.localRotation=Quaternion.Euler(age<.85f && delay?-108:-25,0,0);
            guardArm.localRotation=Quaternion.Euler(view.Session.Guard.Shielded?-72:0,0,0);
            courier.localScale=new Vector3(1,view.Session.Courier.Health==1?.87f:1,1);
        }
    }
}
