using UnityEngine;

namespace NightBridge
{
    public sealed partial class NightBridgeLab
    {
        // Repeated lit windows are deliberately sparse. The tower silhouette is a landmark.
        void Landmark()
        {
            const float z=23;
            for(int i=0;i<4;i++)
            {
                float x=2.55f+(i-1.5f)*.48f;
                float h=9.3f-Mathf.Abs(i-1.5f)*1.8f;
                Shape("Tower rib",PrimitiveType.Cube,new Vector3(x,h*.5f,z),
                    new Vector3(.40f,h,.85f),"C5D7E1");
                Shape("Beacon",PrimitiveType.Cube,new Vector3(x,h,z),
                    new Vector3(.41f,.2f,.88f),"FFE4A6");
            }
            for(int i=0;i<3;i++)
                Shape("Relay",PrimitiveType.Cube,new Vector3(2.55f,4.7f+i*.4f,z),new Vector3(2.38f,.09f,1),"91FFF9");
        }

        void StreetDetails()
        {
            Landmark();
            for(int i=0;i<2;i++)
            {
                float x=i==0?-4.84f:4.84f;
                Shape("Pier",PrimitiveType.Cube,new Vector3(x,3.2f,11),new Vector3(.44f,6.4f,.66f),"223343");
                Shape("Signal",PrimitiveType.Cube,new Vector3(x,6.45f,11),new Vector3(.38f,.21f,.52f),"FF2338");
                for(int z=-9;z<=9;z+=4)
                    Beam(transform,new Vector3(x,6.38f,11),new Vector3(x,1,z),.047f,"162633");
                for(int z=-12;z<=12;z+=3)
                    Shape("Reflector",PrimitiveType.Cube,new Vector3(x,.73f,z),new Vector3(.12f,.08f,.43f),"FFE4A6");
                // The barriers stand beyond the walkable section and leave the landmarks readable.
                for(int z=-1;z<=1;z+=2)
                {
                    var barrier=Pivot(transform,"Closed lane",new Vector3(x*.51f,.43f,z*10.5f));
                    barrier.localRotation=Quaternion.Euler(0,i==0?6:-12,0);
                    Shape("Concrete",PrimitiveType.Cube,Vector3.zero,new Vector3(4.3f,.86f,.54f),"465261",false,barrier);
                    for(int j=-3;j<=3;j++)
                        Shape("Hazard",PrimitiveType.Cube,new Vector3(.56f*j,0,-.28f*z),new Vector3(.2f,.71f,.03f),
                            "E19B42",false,barrier).localRotation=Quaternion.Euler(0,0,-24);
                }
            }

            // Chipped lane markings, expansion joints and the fracture around the support.
            for(int z=-10;z<=10;z+=4)
                Shape("Joint",PrimitiveType.Cube,new Vector3(0,.006f,z),new Vector3(9.5f,.009f,.048f),"172536");
            for(int j=0;j<7;j++)
            {
                Vector3 a=new Vector3(0,.012f,5);
                for(int n=0;n<5;n++)
                {
                    var b=a+Quaternion.Euler(0,j*51+(n%2==0?15:-18),0)*Vector3.forward*(.55f+.08f*n);
                    Beam(transform,a,b,.025f,"15202B");
                    a=b;
                }
            }
            for(int k=0;k<3;k++)
                Shape("Warning band",PrimitiveType.Cylinder,new Vector3(0,1.12f+.21f*k,5),
                    new Vector3(1.12f,.043f,1.12f),"F6AD52");
            // A snapped sign hangs from the bridge pillar.
            var sign=Pivot(transform,"Checkpoint",new Vector3(0,2.76f,4.40f));
            sign.localRotation=Quaternion.Euler(0,0,-6);
            Shape("Board",PrimitiveType.Cube,Vector3.zero,new Vector3(1.6f,.66f,.09f),"13303E",false,sign);
            for(int j=0;j<3;j++)
                for(int k=0;k<2;k++)
                    Shape("Chevron",PrimitiveType.Cube,new Vector3((j-1)*.4f,k==0?.088f:-.088f,-.06f),
                        new Vector3(.29f,.07f,.02f),"FFE4A6",false,sign).localRotation=Quaternion.Euler(0,0,k==0?38:-38);

            foreach(int k in new[]{-1,1})
            {
                var source=Pivot(transform,"Sodium lamp",new Vector3(3.9f*k,4,-4));
                var light=source.gameObject.AddComponent<Light>();
                light.type=LightType.Point;
                light.color=k<0?new Color(1,.63f,.35f):new Color(.32f,.64f,1);
                light.range=10;
                light.intensity=5;
            }
        }
    }
}
