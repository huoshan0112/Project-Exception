using UnityEngine;

sealed partial class IceDistrict
{
    // Build circles as separate bands. Cap with a fan so there is no
    // z-fighting where a narrower band sits on the previous one.
    void Drum(string key,float x,float y,float z,float r,float height,int sides=16){
        Vector3 center=new Vector3(x,y,z),up=Vector3.up*height;
        Vector3 previous=Vector3.right*r;
        for(int i=1;i<=sides;i++){
            float a=i*(Mathf.PI*2/sides);
            var next=new Vector3(Mathf.Cos(a)*r,0,Mathf.Sin(a)*r);
            Face(key,center+previous,up,next-previous);
            int at=positions.Count;
            positions.Add(center+up);
            positions.Add(center+next+up);
            positions.Add(center+previous+up);
            uv.Add(Vector2.zero);uv.Add(new Vector2(next.x,next.z));uv.Add(new Vector2(previous.x,previous.z));
            faces[key].Add(at);faces[key].Add(at+1);faces[key].Add(at+2);
            previous=next;
        }
    }

    void FerryLight(){
        const float x=34.13f,z=63;
        Drum("Stone",x,-1.81f,z,4.96f,2.91f);
        Drum("Lime",x,1.1f,z,3.55f,2.56f);
        Drum("Jade",x,3.66f,z,3.72f,.177f);
        for(int j=0;j<5;j++){
            float y=3.837f+j*2.655f,r=2.48f-.184f*j;
            Drum(j==1 || j==3?"Rose":"Paint",x,y,z,r,2.651f,24);
            Drum("Lime",x,y+2.469f,z,r+.118f,.177f,24);
            for(int k=-1;k<=1;k++){
                float angle=k*60,a=angle*Mathf.Deg2Rad;
                Box("Dark",x-r*Mathf.Sin(a),y+1.46f,z-r*Mathf.Cos(a),.566f,1.017f,.107f,false,angle);
                Box("Jade",x-r*Mathf.Sin(a),y+.906f,z-r*Mathf.Cos(a),.781f,.135f,.269f,false,angle);
            }
        }
        Drum("Jade",x,17.111f,z,2.661f,.297f,24);
        Drum("Paint",x,17.413f,z,1.528f,.846f);
        Drum("Lamp",x,18.261f,z,1.475f,1.869f);
        for(int i=0;i<16;i++){
            float a=i*Mathf.PI/8,b=a+Mathf.PI/8;
            float u=x+2.59f*Mathf.Cos(a),v=z+2.59f*Mathf.Sin(a);
            Box("Jade",u,17.873f,v,.069f,1.061f,.069f);
            Run("Jade",u,v,x+2.59f*Mathf.Cos(b),z+2.59f*Mathf.Sin(b),18.359f,.077f,.068f);
            if(i%2==0)Box("Dark",x+1.478f*Mathf.Cos(a),19.21f,z+1.478f*Mathf.Sin(a),.123f,1.935f,.123f);
        }
        for(int j=0;j<6;j++)Drum("Rose",x,20.128f+j*.197f,z,1.915f-.287f*j,.198f);
        Drum("Brass",x,21.32f,z,.102f,1.588f,8);
    }

    void Wharf(){
        // A masonry return makes the lane dogleg and blocks the view of
        // the water at ground level. Its doors face the river landing.
        // A tide notice on the short return and a recessed side door
        // overlap in projection but leave a cart-width turn on the ground.
        Box("Paint",26.138f,1.422f,18.72f,3.62f,2.856f,.344f,true);
        Box("Jade",26.138f,2.888f,18.72f,3.731f,.136f,.443f);
        Box("Jade",26.138f,.366f,18.533f,3.622f,.763f,.057f);
        Box("Lime",26.138f,.771f,18.501f,3.622f,.066f,.124f);
        Box("Wood",26.309f,1.816f,18.496f,2.74f,1.406f,.124f);
        Box("Dark",26.309f,1.816f,18.406f,2.62f,1.286f,.081f);
        Label("江 湾 渡 口",26.31f,2.086f,18.353f,.334f);
        Label("候 船 廊    →    堤 岸",26.31f,1.576f,18.353f,.16f);
        Box("Lamp",26.294f,2.651f,18.407f,1.46f,.051f,.092f);
        Box("Tile",26.098f,1.414f,16.15f,1.019f,2.839f,.298f,true);
        Box("Jade",26.098f,2.855f,16.15f,1.151f,.124f,.418f);
        Box("Wood",26.098f,1.64f,15.971f,.911f,1.226f,.091f);
        Box("Dark",26.098f,1.64f,15.91f,.785f,1.103f,.051f);
        Box("Rose",26.098f,2.017f,15.863f,.768f,.283f,.052f);
        Label("今 日 潮 汐",26.098f,2.012f,15.832f,.099f);
        // Sample board for the scene, not a simulation of ferry service.
        string[] tides={"涨  05:48","退  11:36","涨  17:22","退  23:51"};
        for(int j=0;j<4;j++){
            Label(tides[j],26.098f,1.753f-.181f*j,15.879f,.096f);
            if(j<3)Box("Jade",26.099f,1.662f-.181f*j,15.882f,.652f,.007f,.004f);
        }
        Box("Paint",26.614f,2.729f,15.257f,.445f,5.63f,3.672f,true);
        Box("Lime",26.604f,5.603f,15.261f,.811f,.214f,3.919f);
        // Stop the base course at the noticeboard and resume behind it.
        Box("Jade",26.37f,.552f,14.707f,.108f,1.183f,2.572f);
        Box("Tile",26.292f,1.153f,14.661f,.086f,.089f,2.478f);
        Box("Jade",26.37f,.552f,16.695f,.108f,1.183f,.798f);
        Box("Tile",26.292f,1.153f,16.695f,.086f,.089f,.798f);
        for(int i=0;i<5;i++){
            float x=27.442f+1.391f*i;
            Box("Wood",x,1.489f,13.866f,1.379f,3.02f,.14f);
            for(int k=0;k<6;k++)
                Box("Jade",x-.529f+.214f*k,1.398f,13.971f,.196f,2.71f,.091f);
            Box("Dark",x,2.085f,14.057f,1.113f,1.137f,.082f);
            for(int k=0;k<5;k++)
                Box("Wood",x-.433f+.219f*k,2.079f,14.117f,.048f,1.153f,.067f);
            Box("Lime",x,3.854f,14.632f,1.394f,.155f,2.283f);
            Box("Jade",x,3.992f,15.778f,1.393f,.287f,.087f);
            Box("Dark",x,5.629f,13.82f,1.074f,1.995f,.183f);
            for(int k=0;k<8;k++)
                Box("Jade",x,4.776f+.235f*k,13.968f,1.016f,.143f,.142f);
        }
        Box("Rose",30.253f,3.345f,13.96f,6.913f,.734f,.213f);
        Label("南 洄  ·  江 湾 渡 口",30.25f,3.354f,14.073f,.411f,180);
        foreach(float x in new[]{27.866f,32.694f}){
            Drum("Lime",x,0,15.403f,.154f,3.838f);
            Drum("Jade",x,0,15.403f,.175f,.793f);
            Block(new Vector3(x,1.919f,15.403f),new Vector3(.33f,3.84f,.33f),Quaternion.identity);
            Box("Lamp",x,3.721f,14.69f,1.314f,.071f,.124f);
        }
        // Two slatted seats look across the navigation channel.
        foreach(float x in new[]{28.98f,31.594f}){
            for(int j=0;j<5;j++)Box("Wood",x,.471f,15.747f+.091f*j,2.226f,.058f,.079f);
            for(int j=0;j<4;j++)Box("Wood",x,.647f+.106f*j,15.728f,2.218f,.09f,.059f);
            foreach(int s in new[]{-1,1}){
                Box("Jade",x+.914f*s,.502f,15.68f,.079f,1.021f,.069f);
                Box("Jade",x+.914f*s,.23f,16.119f,.079f,.47f,.069f);
            }
            Block(new Vector3(x,.514f,15.938f),new Vector3(2.23f,1.028f,.54f),Quaternion.identity);
        }
        foreach(float x in new[]{25.21f,33.55f}){
            Drum("Jade",x,0,20.86f,.148f,.701f);
            Drum("Dark",x,.702f,20.86f,.062f,3.249f);
            Drum("Brass",x,3.951f,20.86f,.239f,.096f);
            Drum("Lamp",x,4.047f,20.86f,.167f,.407f);
            Drum("Jade",x,4.455f,20.86f,.262f,.142f);
            Block(new Vector3(x,1.98f,20.86f),new Vector3(.267f,3.96f,.267f),Quaternion.identity);
        }
    }
}
