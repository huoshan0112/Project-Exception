using System;
using UnityEngine;

// The grocer is mounted at z=-15.52 facing the ice room. The local +Z
// axis runs into the shop. All wares share the original enamel mesh.
sealed partial class IceEnamel
{
    void StockGrocer(){
        void Tin(float x,float y,float z,float radius,float height,int label,bool glass){
            // Revolve a short profile about the foot of each bottle or tin.
            int n=z>1?8:12;
            Vector3 P(int i,float r,float h){
                float a=2*Mathf.PI*i/n;
                return new Vector3(x+r*Mathf.Cos(a),y+h,z+r*Mathf.Sin(a));
            }
            void Wall(float a,float b,float u,float v,int color){
                for(int i=0;i<n;i++)
                    Quad(P(i,a,u),P(i,b,v),P(i+1,b,v),P(i+1,a,u),color);
            }
            float h=glass?height*.64f:height;
            int baseColor=glass?Ink:label;
            Wall(radius*.9f,radius,0,.012f,baseColor);
            Wall(radius,radius,.012f,h*.31f,baseColor);
            Wall(radius,radius,h*.31f,h*.37f,Cream);
            Wall(radius,radius,h*.37f,h*.73f,label);
            Wall(radius,radius,h*.73f,h*.8f,Smoke);
            Wall(radius,radius,h*.8f,h,baseColor);
            if(glass){
                Wall(radius,.013f,h,h+.035f,Ink);
                Wall(.013f,.013f,h+.035f,height-.01f,Ink);
                radius=.016f;
            }
            Wall(radius,radius,height-.01f,height+.002f,Gold);
            for(int i=1;i<n/2;i++)
                Quad(P(0,radius,height+.002f),P(2*i+1,radius,height+.002f),
                     P(2*i,radius,height+.002f),P(2*i-1,radius,height+.002f),Gold);
        }
        // An irregular run of biscuits, tinned tea and spare wrapping paper.
        // Keep the price tickets on the lips, never floating in front of stock.
        int[] inks={Red,Ink,Crust,Sea,Umber,Edge,Gold};
        for(int row=0;row<6;row++){
            float y=.45f+row*.398f;
            for(int bay=0;bay<3;bay++){
                float centre=(bay-1)*.984f;
                if(row==1 && bay==2)continue;
                for(int i=0;i<6;i++){
                    if((i*17+row*3+bay*5)%13==0)continue;
                    float x=centre+(i-2.5f)*.148f;
                    int tint=inks[(bay*3+row+i/3)%inks.Length];
                    float height=.155f+.035f*((row*2+i/3+bay)%4);
                    float z=2.59f+.011f*((i*3+bay)%4);
                    if((row+bay)%3==0){
                        Tin(x,y,z,.061f,height,tint,false);
                    }else{
                        Solid(x,y+height*.5f,z,.134f,height,.157f,tint);
                        Solid(x,y+height*.58f,z-.08f,.108f,.052f,.005f,Cream);
                        Solid(x,y+height*.22f,z-.08f,.125f,.011f,.005f,Gold);
                    }
                }
                Solid(centre-.12f,y-.048f,2.431f,.165f,.065f,.012f,Paper);
                Solid(centre-.145f,y-.048f,2.423f,.077f,.013f,.005f,Red);
            }
        }
        // Bulk deliveries on the two returns leave the passage behind
        // the counter clear. Face the stamps and tape into the aisle.
        for(int side=-1;side<=1;side+=2)for(int row=0;row<5;row++){
            float y=.586f+.403f*row;
            for(int j=0;j<5;j++){
                if((j+row+side+1)%4==0 || (row==4 && j<3))continue;
                float z=.999f+.316f*j;
                float height=.155f+((j+row)%3)*.041f;
                int ink=inks[(j/2+row+side+1)%inks.Length];
                Solid(side*1.492f,y+height*.5f,z,.234f,height,.296f,row%2==0?Trace:ink);
                Solid(side*1.371f,y+height*.61f,z,.009f,.071f,.204f,row%2==0?ink:Paper);
                Solid(side*1.492f,y+height+.002f,z,.236f,.005f,.04f,Gold);
                Solid(side*1.366f,y+height*.5f,z,.005f,height,.04f,Gold);
            }
        }
        // Bamboo sun screen in the upper part of the hatch.
        for(int i=0;i<15;i++)
            Solid(.02f,2.74f-.019f*i,-.018f,2.52f,.016f,.02f,i%4==0?Crust:Trace);
        foreach(float x in new[]{-.98f,-.35f,.32f,.96f})
            Solid(x,2.606f,-.032f,.009f,.281f,.01f,Edge);
        Solid(.02f,2.46f,-.03f,2.54f,.033f,.042f,Umber);

        // The glass case at the pavement carries tea caddies and lemonade.
        for(int j=0;j<2;j++)for(int i=0;i<8;i++){
            if((i==2 || i==5) && j==0)continue;
            float x=-1.2f+i*.098f;
            Tin(x,j==0?1.002f:1.282f,.236f+.007f*((i*7)%5),j==0?.032f:.041f,
                j==0?.219f:.153f,inks[(j*5+i/3)%7],j==0);
        }
        for(int i=0;i<3;i++){
            Solid(-1.127f+i*.284f,1.276f,.12f,.163f,.039f,.011f,Paper);
            Solid(-1.163f+i*.284f,1.276f,.113f,.046f,.01f,.004f,Red);
        }
        // Paper-wrapped parcels, taped seams and a mechanical counter scale.
        for(int i=0;i<3;i++){
            float x=1.017f-i*.019f,y=1.051f+.102f*i;
            Solid(x,y,.306f,.397f,.098f,.29f,Trace);
            Solid(x,y,.158f,.047f,.099f,.008f,Fold);
            Solid(x,y+.051f,.306f,.047f,.005f,.295f,Fold);
            Solid(x-.096f,y,.153f,.087f,.041f,.005f,Paper);
        }
        Solid(.347f,1.034f,.316f,.403f,.062f,.292f,Rim);
        Solid(.347f,1.142f,.304f,.328f,.19f,.249f,Sea);
        Disk(34.7f,114.7f,10.44f,Ink,-17.54f);
        Disk(34.7f,114.7f,9.49f,Paper,-17.28f);
        for(int i=-10;i<=10;i++){
            float a=.225f*i,u=Mathf.Sin(a),v=Mathf.Cos(a);
            float r=i%5==0?6.9f:7.8f;
            Stripe(34.7f+u*r,114.7f+v*r,34.7f+u*8.8f,114.7f+v*8.8f,.25f,Ink,-17.12f);
        }
        Band(34.7f,113.4f,34.7f,122,.62f,.13f,Red,-16.84f);
        Disk(34.7f,114.7f,.8f,Gold,-16.76f);
        Solid(.347f,1.252f,.307f,.177f,.034f,.178f,Umber);
        Solid(.347f,1.276f,.307f,.424f,.022f,.314f,Trace);
        Solid(.347f,1.293f,.144f,.427f,.035f,.015f,Smoke);
        // Sun-faded delivery notice hung from two short wires.
        foreach(float x in new[]{-.913f,-.428f})Solid(x,2.31f,-.052f,.006f,.288f,.01f,Ink);
        Solid(-.67f,2.089f,-.057f,.632f,.213f,.027f,Edge);
        Solid(-.67f,2.089f,-.073f,.615f,.198f,.009f,Smoke);
        Solid(-.67f,2.089f,-.081f,.596f,.183f,.011f,Red);
        // Door jambs and a cold drinks cabinet in the right bay.
        Solid(1.48f,1.09f,.008f,.55f,2.174f,.327f,Edge);
        Solid(1.48f,1.107f,-.16f,.523f,2.089f,.033f,Red);
        Solid(1.48f,1.135f,-.18f,.465f,1.604f,.01f,Ink);
        Solid(1.48f,2.027f,-.184f,.47f,.146f,.013f,Cream);
        for(int row=0;row<5;row++){
            float h=.386f+.299f*row;
            Solid(1.48f,h,-.208f,.462f,.017f,.083f,Smoke);
            for(int j=0;j<5;j++){
                if((row*2+j)%9==0)continue;
                Tin(1.306f+.086f*j,h+.009f,-.202f,.032f,.211f+.011f*((row+j)%3),inks[row],true);
            }
        }
        for(int j=0;j<4;j++)Solid(1.48f,.124f+j*.035f,-.191f,.34f,.012f,.021f,Rim);
    }

    public void GrocerType(Func<string,float,float,float,float,TextMesh> sign){
        void Caption(string text,float x,float y,float z,float h,Color color){
            var tag=sign(text,x,y,z,h);
            tag.color=color;
            tag.transform.rotation=Quaternion.Euler(0,180,0);
            tag.transform.SetParent(parent,true);
        }
        Caption("代 寄  包 裹",.67f,2.089f,-15.429f,.083f,new Color(1,.91f,.68f));
        Caption("冰 镇 汽 水",-1.48f,2.029f,-15.324f,.068f,new Color(.53f,.12f,.086f));
    }
}
