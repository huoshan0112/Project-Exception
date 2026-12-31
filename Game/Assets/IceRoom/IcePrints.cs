using UnityEngine;

sealed partial class IceDistrict
{
    // Printed layers are single-sided. All three plates share the same
    // paper and inks as the timber frames. Avoid adding per-print cameras.
    void Print(int poster,float z){
        void Triangle(string ink,float depth,Vector2 a,Vector2 b,Vector2 c){
            if(!faces.TryGetValue(ink,out var tri))
                faces.Add(ink,tri=new System.Collections.Generic.List<int>());
            int n=positions.Count;
            Vector3 P(Vector2 v)=>new Vector3(11.19f+.00058f*depth,2.076f+v.y,z+v.x);
            bool flip=Vector3.Cross(P(b)-P(a),P(c)-P(a)).x<0;
            positions.Add(P(a));positions.Add(P(b));positions.Add(P(c));
            uv.Add(a);uv.Add(b);uv.Add(c);
            tri.Add(n);tri.Add(n+(flip?2:1));tri.Add(n+(flip?1:2));
        }
        void Strip(string ink,float layer,float x0,float y0,float w0,float x1,float y1,float w1){
            var a=new Vector2(x0,y0);
            var b=new Vector2(x1,y1);
            var unit=(b-a).normalized;
            var cross=new Vector2(-unit.y,unit.x);
            Vector2 p=a+w0*.5f*cross,q=b+w1*.5f*cross,r=b-w1*.5f*cross,s=a-w0*.5f*cross;
            Triangle(ink,layer,p,q,r);Triangle(ink,layer,r,s,p);
        }
        void Line(string ink,int layer,float x,float y,float width,float h){
            Strip(ink,layer,x,y-h*.5f,width,x,y+h*.5f,width);
        }
        void Sun(float x,float y,float radius){
            var center=new Vector2(x,y);
            for(int k=0;k<56;k++){
                float a=k*Mathf.PI/28,b=(k+1)*Mathf.PI/28;
                Triangle(poster==0?"Canvas":"Rose",2,center,center+new Vector2(Mathf.Cos(a),Mathf.Sin(a))*radius,
                    center+new Vector2(Mathf.Cos(b),Mathf.Sin(b))*radius);
            }
        }
        Sun(poster==0?-.218f:poster==1?.26f:-.078f,.243f,poster==2?.168f:.118f);
        for(int j=0;j<7;j++){
            float x=.28f*Mathf.Sin(j*3.71f+poster);
            Line("Porcelain",3,x,.117f+.045f*j,.348f-.021f*j,.009f);
        }
        // Broken ridgelines, a seawall and several courses of open water.
        for(int i=0;i<2;i++){
            float Height(int n)=>.016f+.063f*Mathf.Sin(n*.441f+poster*3)+.012f*Mathf.Cos(n*2.418f)-.103f*i;
            for(int j=0;j<32;j++){
                float x=-.53f+.033125f*j;
                var p=new Vector2(x,Height(j));var q=new Vector2(x+.033125f,Height(j+1));
                string ink=i==0?"Jade":"Dark";
                Triangle(ink,5+i,p,q,new Vector2(x,-.213f));
                Triangle(ink,5+i,new Vector2(x,-.213f),q,new Vector2(q.x,-.213f));
            }
        }
        Line("Jade",7,0,-.315f,1.061f,.314f);
        for(int j=0;j<38;j++){
            float u=.364f*Mathf.Sin(j*7.133f+poster),v=-.178f-.282f*Mathf.Abs(Mathf.Cos(1.149f*j));
            Strip(j%3==0?"Dark":poster==2?"Canvas":"Cotton",9,u-.099f,v,.009f,u+.126f,v+.003f,.002f);
        }
        if(poster==0){
            Strip("Ink",11,.134f,-.294f,.754f,.117f,-.142f,.316f);
            for(int i=0;i<5;i++){
                float y=-.17f+.086f*i;
                Strip(i==1 || i==3?"Rose":"Porcelain",12,.14f,y,.179f-.019f*i,.14f,y+.088f,.16f-.019f*i);
                Line("Ink",13,.154f,y+.037f,.021f,.036f);
            }
            Line("Dark",14,.14f,.263f,.135f,.027f);
            Line("Porcelain",15,.14f,.316f,.089f,.077f);
            Line("Dark",16,.14f,.316f,.019f,.077f);
            Strip("Rose",17,.14f,.353f,.136f,.14f,.398f,.013f);
            for(int i=0;i<4;i++){
                float x=-.314f+.078f*i;
                Line("Wood",18,x,-.229f,.023f,.213f-.014f*i);
                Strip("Dark",19,x,-.169f,.007f,x+.075f,-.195f,.008f);
            }
        }else if(poster==1){
            Strip("Rose",11,0,-.294f,.554f,0,-.189f,.815f);
            Line("Ink",12,0,-.197f,.811f,.027f);
            Line("Cotton",13,0,-.132f,.684f,.112f);
            for(int k=-5;k<=5;k++)Line("Dark",14,.059f*k,-.117f,.043f,.062f);
            Line("Rose",15,0,-.063f,.728f,.021f);
            Line("Cotton",16,-.064f,-.017f,.427f,.077f);
            for(int k=0;k<4;k++)Line("Ink",17,.058f*k-.241f,-.014f,.038f,.039f);
            Line("Dark",18,-.064f,.031f,.454f,.019f);
            Line("Rose",19,.059f,.092f,.062f,.119f);
            Line("Dark",20,.059f,.154f,.073f,.029f);
            Strip("Dark",19,-.158f,.033f,.015f,-.158f,.253f,.008f);
            Triangle("Rose",20,new Vector2(-.157f,.251f),new Vector2(-.157f,.205f),new Vector2(-.065f,.238f));
            Strip("Porcelain",22,-.368f,-.271f,.027f,-.519f,-.31f,.006f);
        }else{
            // A late junk cuts across the last reflection of the sun.
            Strip("Ink",14,.071f,-.32f,.484f,.044f,-.205f,.753f);
            Strip("Canvas",15,-.327f,-.214f,.015f,.423f,-.186f,.014f);
            for(int s=0;s<2;s++){
                float x=s==0?-.138f:.171f;
                float h=s==0?.567f:.374f;
                Strip("Wood",16,x,-.208f,.019f,x-.011f,h-.136f,.009f);
                for(int j=0;j<6;j++){
                    float low=j/6f,high=(j+1)/6f;
                    float w=.257f-.127f*low*low,w2=.257f-.127f*high*high;
                    Strip(s==0?"Rose":"Canvas",17,x+w*.39f,-.157f+low*h,w,
                          x+w2*.39f,-.168f+high*h,w2);
                    Line("Dark",18,x+.39f*w,-.159f+low*h,w+.014f,.011f);
                }
            }
            Strip("Ink",19,-.137f,.368f,.006f,-.341f,-.202f,.008f);
            Strip("Ink",20,.167f,.222f,.006f,.399f,-.184f,.007f);
        }
        for(int i=0;i<3;i++){
            float x=.226f-.094f*i,y=.377f+.028f*Mathf.Sin(i*5+poster);
            Strip("Dark",21,x-.039f,y,.005f,x,y-.019f,.012f);
            Strip("Dark",21,x,y-.019f,.012f,x+.036f,y+.008f,.002f);
        }
    }

    // The west wall of the banyan court is the photographer's side wall.
    // Shallow horizontal cases display a small series of ferry prints.
    void ContactSheets(){
        Cell("Studio side and shaded sitting area");
        Box("Paint",10.877f,2.32f,2.159f,.122f,4.691f,8.849f,true);
        Box("Tile",10.954f,.484f,2.159f,.067f,.987f,8.844f);
        Box("Jade",11.012f,.993f,2.159f,.092f,.082f,8.852f);
        Box("Jade",10.978f,.076f,2.159f,.135f,.158f,8.851f);
        Box("Lime",11.006f,4.319f,2.159f,.446f,.192f,8.853f);
        for(int i=0;i<3;i++){
            float z=1.9f+i*1.488f;
            Box("Wood",11.029f,1.974f,z,.144f,1.472f,1.401f);
            Box("Brass",11.107f,1.974f,z,.023f,1.409f,1.344f);
            Box("Dark",11.127f,1.974f,z,.039f,1.379f,1.307f);
            Box("Porcelain",11.155f,1.974f,z,.029f,1.266f,1.21f);
            Box(i==0?"Tile":i==1?"Canvas":"Cotton",11.179f,2.077f,z,.022f,.948f,1.061f);
            // Shoreline, sunset, moorings, tower and the two-deck launch.
            Print(i,z);
            Box("Dark",11.192f,1.474f,z,.061f,.153f,.834f);
            Label(new[]{"南 洄   ·   灯 塔","江 湾   ·   早 班","旧 渡 口   ·   归 舟"}[i],
                  11.231f,1.476f,z,.061f,-90);
        }
        Box("Jade",11.036f,3.098f,3.371f,.234f,.465f,4.467f);
        Box("Rose",11.165f,3.097f,3.371f,.054f,.363f,4.362f);
        Label("江 湾 照 相 馆    ·    渡 口 旧 影",11.202f,3.093f,3.371f,.191f,-90);
        Box("Wood",11.409f,3.394f,3.349f,1.028f,.053f,4.759f);
        for(int j=0;j<23;j++){
            float z=1.098f+.206f*j;
            string mat=j%2==0?"Rose":"Canvas";
            Box(mat,11.425f,3.455f,z,1.04f,.066f,.206f);
            Box(mat,11.919f,3.389f,z,.057f,.213f,.206f);
        }
        foreach(float z in new[]{1.19f,5.58f}){
            Box("Dark",11.428f,3.298f,z,.984f,.049f,.058f);
            Box("Jade",11.143f,3.139f,z,.406f,.363f,.057f);
        }
        Box("Lamp",11.57f,3.357f,3.32f,.094f,.048f,1.386f);
        for(int j=0;j<2;j++){
            float z=-1.794f+j*2.427f;
            Drum("Chrome",11.069f,0,z,.047f,4.419f,10);
            for(int k=0;k<4;k++)Drum("Jade",11.069f,.334f+k*1.184f,z,.069f,.069f,10);
        }
        Box("Wood",10.997f,1.588f,-.637f,.094f,2.143f,1.424f);
        Box("Jade",11.054f,1.588f,-.637f,.048f,1.978f,1.308f);
        for(int k=0;k<12;k++)Box("Dark",11.101f,1.183f+.107f*k,-.637f,.068f,.057f,1.214f);
        // An enamel chess table with a parked game under the banyan.
        const float cx=13.247f,cz=3.762f;
        Drum("Stone",cx,0,cz,.172f,.719f);
        Drum("Jade",cx,.696f,cz,.499f,.073f,32);
        Drum("Lime",cx,.769f,cz,.485f,.017f,32);
        int board=positions.Count;
        Box("Canvas",cx,.8f,cz,.592f,.028f,.649f);
        for(int j=0;j<=9;j++){
            Box("Wood",cx,.816f,cz+(j-4.5f)*.064f,.518f,.005f,.005f);
            if(j==9)continue;
            if(j==0 || j==8)Box("Wood",cx+(j-4)*.064f,.816f,cz,.005f,.005f,.067f);
            foreach(int s in new[]{-1,1})
                Box("Wood",cx+(j-4)*.064f,.816f,cz+s*.161f,.005f,.005f,.259f);
        }
        // Palace diagonals and two opening moves. The markers are placed
        // on the intersections, not in the squares.
        foreach(float side in new[]{-1f,1f})foreach(float tilt in new[]{-1f,1f})
            Box("Wood",cx,.816f,cz+side*.224f,.178f,.004f,.004f,false,tilt*45);
        var names=new GameObject("Xiangqi characters").transform;
        names.SetParent(cell.transform,false);
        marks=names;
        void Piece(int file,int rank,char value,bool red){
            float x=cx+(file-4)*.064f,z=cz+(rank-4.5f)*.064f;
            Drum("Wood",x,.817f,z,.028f,.018f,12);
            Drum(red?"Rose":"Ink",x,.835f,z,.026f,.004f,12);
            Drum("Porcelain",x,.839f,z,.021f,.001f,12);
            var stone=sign(value.ToString(),x,.841f,z,.033f);
            stone.transform.rotation=Quaternion.Euler(90,red?0:180,0);
            stone.color=red?new Color(.72f,.146f,.077f):new Color(.083f,.152f,.131f);
            stone.transform.SetParent(names,true);
        }
        for(int file=0;file<=8;file++){
            Piece(file,0,"車馬相仕帥仕相馬車"[file],true);
            Piece(file==7?6:file,file==7?7:9,"車馬象士將士象馬車"[file],false);
            if(file%2==0){
                Piece(file,3,'兵',true);
                Piece(file,6,'卒',false);
            }
        }
        Piece(1,2,'炮',true);
        Piece(4,2,'炮',true);
        Piece(1,7,'砲',false);
        Piece(7,7,'砲',false);
        // Rotate the whole board, inscriptions included, to face the seats.
        var center=new Vector3(cx,0,cz);
        var rotation=Quaternion.Euler(0,90,0);
        for(int i=board;i<positions.Count;i++)positions[i]=center+rotation*(positions[i]-center);
        marks.RotateAround(center,Vector3.up,90);
        Block(new Vector3(cx,.421f,cz),new Vector3(.884f,.841f,.924f),Quaternion.identity);
        foreach(int side in new[]{-1,1}){
            float x=cx+side*.839f;
            Drum("Stone",x,.001f,cz,.143f,.362f);
            Drum("Wood",x,.363f,cz,.216f,.077f,24);
            Block(new Vector3(x,.219f,cz),new Vector3(.42f,.438f,.42f),Quaternion.identity);
        }
    }
}
