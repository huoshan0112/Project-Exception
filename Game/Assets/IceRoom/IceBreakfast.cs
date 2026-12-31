using System;
using UnityEngine;

// Local coordinates are millimetres on the paper, with its top away from
// the reader. The printed marks and solids batch with one atlas per shop.
sealed partial class IceEnamel
{
    const int Paper=8, Fold=9, Trace=10, Umber=11, Crust=12, Flake=13, Rim=14, Print=15;
    public void WindowTables(Func<string,float,float,float,float,TextMesh> sign){
        void SetTable(string name,Vector3 start,float yaw){
            Mount(name,start,false,false);
            panels[panels.Count-1].transform.rotation=Quaternion.Euler(0,yaw,0);
        }
        void Letter(string text,float x,float z,float level,float size,Color tint){
            var panel=panels[panels.Count-1].transform;
            var label=sign(text,0,0,0,size*.001f);
            label.color=tint;
            label.transform.SetParent(panel,false);
            label.transform.localPosition=At(x,z,level);
            label.transform.localRotation=Quaternion.Euler(90,0,0);
        }
        var deep=new Color(.105f,.274f,.274f);
        var stamp=new Color(.61f,.18f,.085f);
        // The commuter has taken the receipt off the tray. The stripe
        // and ferry emblem belong to the same transit card.
        Slip();
        SetTable("Breakfast receipt and travel card",new Vector3(-1.545f,.796f,1.818f),-78);
        Letter("岭南冰室",0,50,1.65f,12,deep);
        Letter("取 餐   13",0,25,1.65f,10,stamp);
        Letter("冻柠茶   8\n蛋  挞   5",0,0,1.65f,8,deep);
        Letter("合计   13",0,-37,1.65f,9,deep);
        Letter("南洄通",114,-48,2.5f,7,new Color(1,.95f,.77f));
        // The other customer has spread out a folded transport leaflet
        // and laid their spectacles across the fold to look outside.
        Leaflet();
        SetTable("Folded route guide and reading glasses",new Vector3(1.682f,.796f,2.006f),96);
        Letter("南  洄  公  交", -80,90,4,19,deep);
        Letter("江湾路北站",82,90,4,16,deep);
        Letter("07   渡口\n12   南涌\n25   江湾",84,32,4,13,deep);
    }
    static Vector3 At(float x,float z,float level){
        return new Vector3(x,level,z)*.001f;
    }
    void Patch(float x,float z,float w,float d,float y,int tint){
        Quad(At(x,z,y),At(x,z+d,y),At(x+w,z+d,y),At(x+w,z,y),tint);
    }
    void Rule(float x,float z,float u,float v,float w,float y,int tint){
        var a=At(x,z,y);var b=At(u,v,y);
        var half=Vector3.Cross(b-a,Vector3.up).normalized*(.0005f*w);
        Quad(a+half,b+half,b-half,a-half,tint);
    }
    // Four faces for the wire, including arms that rise off the page.
    void Wire(Vector3 a,Vector3 b,float width,int color){
        var side=Vector3.Cross(b-a,Vector3.up).normalized*(width*.0005f);
        var high=Vector3.Cross(side,b-a).normalized*(width*.0005f);
        Quad(a+side+high,b+side+high,b-side+high,a-side+high,color);
        Quad(a-side-high,b-side-high,b+side-high,a+side-high,color);
        Quad(a-side+high,b-side+high,b-side-high,a-side-high,color);
        Quad(a+side-high,b+side-high,b+side+high,a+side+high,color);
    }
    void Mark(float x,float z,float radius,float start,float stop,float width,float y,int tint){
        for(int i=0;i<32;i++){
            Vector3 P(int n,float r){
                float angle=Mathf.Lerp(start,stop,n/32f);
                return At(x+r*Mathf.Cos(angle),z+r*Mathf.Sin(angle),y);
            }
            float r=radius+width*(.84f+.16f*Mathf.Sin(1.9f*i));
            Quad(P(i,radius),P(i+1,radius),P(i+1,r),P(i,r),tint);
        }
    }
    void Slip(){
        Patch(-39,-69,80,141,.33f,Trace);
        Patch(-40,-68,80,140,.87f,Paper);
        for(int j=0;j<16;j++){
            float x=-40+5*j;
            Quad(At(x,-68,.87f),At(x+5,-68,.87f),At(x+3,-71,1.3f),At(x+2,-71,1.2f),Paper);
        }
        Patch(-35,39,70,1.5f,1.15f,Sea);
        for(int j=0;j<12;j++)Patch(-35+j*6,-20,3.4f,1,1.15f,Umber);
        for(int j=0;j<16;j++)Patch(-29+j*3.6f,-60,1+(j*7)%3,9,1.15f,Ink);
        // Transit card, 86 x 54 mm. Leave space for the receipt.
        // Laminated pass. Three millimetre corner radii and a dark keyline.
        void Card(float x,float z,float h,int tint){
            Patch(x+3,z,80,54,h,tint);
            Patch(x,z+3,3,48,h,tint);
            Patch(x+83,z+3,3,48,h,tint);
            for(int j=0;j<4;j++){
                float cx=x+(j==0 || j==3?83:3);
                float cz=z+(j<2?51:3);
                Mark(cx,cz,.01f,j*Mathf.PI/2,(j+1)*Mathf.PI/2,3,h,tint);
            }
        }
        Card(55.6f,-94.7f,.36f,Umber);
        Card(55,-94,1.4f,Sea);
        Patch(56,-87,84,5,1.7f,Gold);
        Patch(56,-80,84,2,1.7f,Cream);
        Patch(93,-67,37,12,1.7f,Hills);
        Rule(89,-68,133,-68,4,1.9f,Paper);
        for(int k=0;k<4;k++)Patch(98+7*k,-62,4,4,2,Ink);
        Patch(67,-71,6,22,1.8f,Paper);
        Patch(65,-56,10,2,2.1f,Paper);
        // Scattered pastry flakes on the plate side of the slip.
        for(int i=0;i<10;i++){
            float x=-48+38*Mathf.Sin(i*3.86f),z=117+25*Mathf.Cos(i*1.84f);
            float w=2+i%4;
            var a=At(x-w,z,.5f);var b=At(x,z+w*.61f,.5f);
            var c=At(x+w*.84f,z,.5f);var d=At(x+1,z-w*.56f,.5f);
            var top=At(x+.5f,z,w*.67f);
            Quad(a,b,top,top,Flake);Quad(b,c,top,top,Crust);
            Quad(c,d,top,top,Flake);Quad(d,a,top,top,Crust);
        }
    }
    void Leaflet(){
        Patch(-153,-110,310,218,.44f,Trace);
        Patch(-154,-108,309,218,1,Fold);
        Patch(-156,-106,310,218,1.55f,Paper);
        Patch(-152,-109,307,219,2.06f,Fold);
        Patch(-155,-105,147,216,2.6f,Paper);
        Patch(8,-105,147,216,2.6f,Paper);
        Quad(At(-8,-105,2.6f),At(-8,111,2.6f),At(0,111,5),At(0,-105,5),Fold);
        Quad(At(0,-105,5),At(0,111,5),At(8,111,2.6f),At(8,-105,2.6f),Paper);
        foreach(int edge in new[]{-145,16}){
            Patch(edge,71,130,3,3.2f,Red);
            Patch(edge,66,130,1,3.2f,Red);
            for(int line=0;line<5;line++){
                Patch(edge,-96+line*5.2f,115-(line*17)%32,1.8f,3.1f,Print);
            }
        }
        for(int lane=0;lane<3;lane++){
            float x=-137+lane*7;
            Rule(x,-37,x+44,7,2.8f,3.4f,Sea);
            Rule(x+44,7,x+44,46,2.8f,3.4f,Sea);
        }
        Rule(-135,39,-79,-17,3,3.55f,Red);
        Rule(-79,-17,-31,-17,3,3.55f,Red);
        foreach(var point in new[]{new Vector2(-135,39),new Vector2(-93,-3),new Vector2(-31,-17)})
            Mark(point.x,point.y,3,0,2*Mathf.PI,2.4f,3.8f,Ink);
        for(int i=0;i<3;i++)Patch(26,49-19*i,5,6,3.4f,i==0?Red:Sea);
        Mark(64,49,14,0,6.27f,1.7f,3.8f,Red);
        Rule(50,41,68,36,1.2f,3.9f,Red);
        // A crease, one dog-ear and interrupted tide marks from a cold cup.
        Quad(At(-155,84,2.61f),At(-155,111,2.61f),At(-128,111,2.61f),At(-140,99,3),Fold);
        Quad(At(-155,84,2.8f),At(-128,111,2.8f),At(-131,88,6),At(-131,88,6),Smoke);
        Mark(56,173,37,.1f,3.1f,1.6f,.56f,Trace);
        Mark(56,173,37,3.5f,5.7f,2.1f,.56f,Trace);
        // Folding temples lie underneath the rims, one over the other.
        foreach(int s in new[]{-1,1}){
            Vector3 Lens(float a){
                return At(32*s+26*Mathf.Cos(a),-40+18*Mathf.Sin(a),9.5f+1.6f*Mathf.Sin(a));
            }
            for(int i=0;i<28;i++)
                Wire(Lens(i*Mathf.PI/14),Lens((i+1)*Mathf.PI/14),2.6f,Rim);
            // Small edge glints locate the lenses without a transparent pass.
            for(int i=0;i<4;i++)
                Wire(Lens((i+7)*Mathf.PI/14),Lens((i+8)*Mathf.PI/14),.8f,Gold);
            Rule(s*57,-44,-46*s,-51+s*4,3.4f,3.64f,Trace);
            var hinge=At(s*60,-40,10);
            var elbow=At(s*58,-44,5.6f+s*1.1f);
            Wire(hinge,elbow,3,Gold);
            Wire(elbow,At(-48*s,-49+s*4,6.8f+s*1.1f),2.5f,Umber);
            Wire(At(-48*s,-49+s*4,6.8f+s*1.1f),At(-60*s,-55+s*4,4.6f),3.4f,Rim);
        }
        Wire(At(-7,-37,9.6f),At(7,-37,9.6f),2.5f,Gold);
    }
}
