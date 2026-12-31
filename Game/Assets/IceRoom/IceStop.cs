using System;
using UnityEngine;

// North stop. The boarding edge extends 60 cm beyond the old kerb,
// leaving the building-side path open behind the information panel.
sealed partial class IceEnamel
{
    const float PostX=5.98f,PostZ=-13.755f;
    public const float PlatformEdge=-13.4f;
    const float BoardYaw=51;
    void Solid(float x,float y,float z,float w,float h,float d,int tint){
        var a=new Vector3(x-w*.5f,y+h*.5f,z-d*.5f);
        var b=a+Vector3.right*w;
        var c=b-Vector3.up*h;
        var e=c-Vector3.right*w;
        var t=Vector3.forward*d;
        Quad(a,b,c,e,tint);
        Quad(b+t,a+t,e+t,c+t,tint);
        Quad(a+t,b+t,b,a,tint);
        Quad(e,c,c+t,e+t,tint);
        Quad(a,e,e+t,a+t,tint);
        Quad(c,b,b+t,c+t,tint);
    }

    void Post(float y,float h,float r,float top,int tint){
        const int n=20;
        Vector3 Point(int i,float radius,float height){
            float a=i*2*Mathf.PI/n;
            return new Vector3(Mathf.Cos(a)*radius,height,Mathf.Sin(a)*radius);
        }
        for(int i=0;i<n;i++){
            Quad(Point(i,r,y),Point(i,top,y+h),Point(i+1,top,y+h),Point(i+1,r,y),tint);
            if(i>0 && i<n-1){
                int start=xyz.Count;
                xyz.Add(Point(0,top,y+h));xyz.Add(Point(i+1,top,y+h));xyz.Add(Point(i,top,y+h));
                for(int j=0;j<3;j++){indices.Add(start+j);uv.Add(new Vector2((tint+.5f)/colors.width,.5f));}
            }
        }
    }

    void Landing(){
        // Replace the temporary pair of duplicate route signs from the FBX.
        foreach(var mesh in parent.GetComponentsInChildren<MeshRenderer>())
            if(mesh.name.StartsWith("Waiting_",StringComparison.Ordinal))mesh.enabled=false;
        var barriers=parent.Find("Collision");
        foreach(var b in barriers.GetComponents<BoxCollider>()){
            if(Mathf.Abs(b.center.z+13.78f)<.01f && Mathf.Abs(b.size.x-.828f)<.01f)
                b.enabled=false;
        }
        const float left=-1.8f,right=7.8f,back=-14.08f;
        float length=right-left,depth=PlatformEdge-back;
        Solid(0,-.067f,0,length,.14f,depth,Umber);
        for(int i=0;i<24;i++){
            float x=(i-11.5f)*.4f;
            Solid(x,.005f,-.08f,.397f,.006f,.516f,(i%5==1)?Trace:Fold);
            Solid(x,-.041f,.26f,.398f,.098f,.158f,Smoke);
            Solid(x,.009f,.196f,.396f,.002f,.046f,Gold);
            // Two rows of raised warning studs, interrupted at the door marks.
            if(i<3 || i>20)continue;
            for(int j=0;j<6;j++)for(int k=0;k<2;k++)
                Solid(x+(j-2.5f)*.064f,.011f,.044f+k*.065f,.031f,.006f,.031f,Crust);
        }
        foreach(float x in new[]{1.16f,2.48f}){
            Solid(x,.01f,-.071f,.055f,.004f,.398f,Paper);
            Solid(x+(x<1.8f?.085f:-.085f),.01f,-.28f,.225f,.004f,.043f,Paper);
        }
        Mount("Jiangwan North boarding edge",new Vector3((left+right)*.5f,0,(back+PlatformEdge)*.5f),false);
        var platform=panels[panels.Count-1].AddComponent<BoxCollider>();
        platform.size=new Vector3(length,.123f,depth);
        platform.center=Vector3.down*.0535f;
    }

    public void NorthStop(Func<string,float,float,float,float,TextMesh> sign){
        Landing();
        Post(.007f,.13f,.154f,.138f,Rim);
        Post(.137f,.26f,.129f,.083f,Ink);
        Post(.397f,2.81f,.064f,.051f,Print);
        Post(3.207f,.081f,.061f,.027f,Gold);
        foreach(float h in new[]{.165f,.37f,.476f,.558f,2.759f})
            Post(h,.035f,.102f+(h<.25f?.032f:0),.098f+(h<.25f?.032f:0),h==.476f?Cream:Gold);
        Mount("Cast iron bus stop post",new Vector3(PostX,0,PostZ),false);
        var pole=panels[panels.Count-1].AddComponent<BoxCollider>();
        pole.center=Vector3.up*1.56f;
        pole.size=new Vector3(.31f,3.12f,.31f);

        // A double-faced street name against the sky and an angled, eye-level
        // route card for a passenger standing on the building side.
        var cream=new Color(1,.94f,.8f);
        var ink=new Color(.08f,.245f,.208f);
        void Text(string caption,float x,float y,float z,float size,Color color){
            var label=sign(caption,0,0,0,size);
            label.transform.SetParent(panels[panels.Count-1].transform,false);
            label.transform.localPosition=new Vector3(x,y,z);
            label.color=color;
        }
        Solid(0,0,0,1.84f,.425f,.116f,Rim);
        for(int side=-1;side<=1;side+=2){
            Solid(0,0,side*.06f,1.812f,.398f,.012f,Cream);
            Solid(0,0,side*.069f,1.774f,.363f,.012f,Ink);
        }
        Mount("Jiangwan Road northbound sign",new Vector3(PostX,3.04f,PostZ),true);
        Text("江 湾 路 · 北 站",0,0,-.078f,.177f,cream);
        var back=sign("江 湾 路 · 北 站",PostX,3.04f,PostZ-.078f,.177f);
        back.transform.SetParent(panels[panels.Count-1].transform,true);

        Solid(0,0,0,.832f,1.648f,.084f,Ink);
        Solid(0,0,-.043f,.797f,1.614f,.014f,Gold);
        Solid(0,0,-.051f,.778f,1.591f,.012f,Paper);
        Solid(0,.584f,-.06f,.77f,.41f,.009f,Ink);
        for(int j=0;j<3;j++){
            float y=.228f-.292f*j;
            Solid(-.248f,y,-.063f,.233f,.188f,.012f,j==0?Red:j==1?Sea:Ink);
            Solid(.086f,y-.045f,-.061f,.342f,.008f,.009f,Print);
            for(int k=0;k<5;k++)Disk(-7+k*7.6f,y*100-4.5f,k==0?1.13f:.77f,k==0?Red:Sea,6.85f);
            Stripe(-35,y*100-13,35,y*100-13,.42f,Trace,6.2f);
        }
        // Ferry silhouette and ripples also occur over the ice room door.
        Band(-16,-67,12,-67,2.8f,3.8f,Sea,6.2f);
        Band(-12,-63,8,-63,3.2f,3.2f,Ink,6.25f);
        Band(-6,-59,3,-59,2.5f,2.5f,Sea,6.3f);
        Disk(15,-59,4,Red,6.4f);
        for(int i=0;i<3;i++)Stripe(-24+i*3,-71-i*2,21-i*3,-71-i*2,.64f,Print,6.31f);
        foreach(float x in new[]{-37f,37f})foreach(float y in new[]{-77f,77f})
            Disk(x,y,.77f,Trace,6.87f);
        var rotation=Quaternion.Euler(0,BoardYaw,0);
        Mount("Ferry connection at Jiangwan North",new Vector3(PostX,1.856f,PostZ)+rotation*Vector3.back*.114f,false);
        var card=panels[panels.Count-1];
        card.transform.rotation=rotation;
        card.transform.localScale=Vector3.one*.885f;
        card.AddComponent<BoxCollider>().size=new Vector3(.832f,1.65f,.14f);
        Text("南  洄  公  交",0,.699f,-.068f,.055f,cream);
        Text("江湾路北站",0,.523f,-.068f,.123f,cream);
        var numbers=new[]{"07","12","25"};
        var names=new[]{"渡 口","南 涌","江 湾"};
        for(int i=0;i<3;i++){
            Text(numbers[i],-.248f,.232f-i*.292f,-.073f,.13f,cream);
            Text(names[i],.11f,.268f-i*.292f,-.068f,.094f,ink);
        }
    }
}
