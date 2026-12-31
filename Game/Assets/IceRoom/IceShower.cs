using UnityEngine;
using UnityEngine.Rendering;

// Positions are fixed in the street. The shader advances each drop independently.
public sealed class IceShower
{
    const int RainCount=3400, EavesCount=96;
    GameObject sheet;
    Mesh drops;
    Material material;

    void Prepare()
    {
        int count=RainCount+EavesCount;
        var anchors=new Vector3[count*4];
        var corners=new Vector2[count*4];
        var seeds=new Vector2[count*4];
        var indices=new int[count*6];
        var random=new System.Random(371);
        float Unit(){return (float)random.NextDouble();}
        for(int i=0;i<count;i++){
            bool edge=i>=RainCount;
            float x=(Unit()-.5f)*(edge?6.55f:19f);
            // The arched trim follows the ellipse in Tools/ice_room.py.
            float height=edge?2.8f+.85f*Mathf.Sqrt(1-x*x/(3.4f*3.4f)):7.8f;
            float z=edge?-2.16f:-2.33f-13*Unit();
            var seed=new Vector2(Unit(),Unit());
            int start=i*4;
            for(int j=0;j<4;j++){
                anchors[start+j]=new Vector3(x,height,z);
                seeds[start+j]=seed;
                corners[start+j]=new Vector2(j<2?-1:1,j==0||j==3?0:1);
            }
            int t=i*6;
            indices[t]=start; indices[t+1]=start+1; indices[t+2]=start+2;
            indices[t+3]=start; indices[t+4]=start+2; indices[t+5]=start+3;
        }
        drops=new Mesh { name="Street rain", vertices=anchors,uv=corners,uv2=seeds,triangles=indices };
        drops.bounds=new Bounds(new Vector3(0,4,-9),new Vector3(22,9,15));
        drops.UploadMeshData(true);
        sheet=new GameObject("Rain and drips");
        sheet.layer=4; // Exclude from the pavement reflection pass.
        sheet.AddComponent<MeshFilter>().sharedMesh=drops;
        material=new Material(Resources.Load<Shader>("IceDrops"));
        var renderer=sheet.AddComponent<MeshRenderer>();
        renderer.shadowCastingMode=ShadowCastingMode.Off;
        renderer.sharedMaterial=material;
    }

    public void Show(float time,float rain,float runoff){
        if(rain<=0 && runoff<=0){
            if(sheet)sheet.SetActive(false);
            return;
        }
        if(!sheet)Prepare();
        sheet.SetActive(true);
        material.SetFloat("_Seconds",time);
        material.SetFloat("_Rain",rain);
        material.SetFloat("_Runoff",runoff);
    }

    public void Dispose(){
        if(sheet)Object.Destroy(sheet);
        if(drops)Object.Destroy(drops);
        if(material)Object.Destroy(material);
    }
}
