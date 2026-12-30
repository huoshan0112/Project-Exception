using System.IO;
using UnityEditor;
using UnityEngine;

// RGB is display colour. Alpha is polished smoothness, read by URP Lit.
public static class IceRoomSurfaces
{
    const int Size = 512;
    const string Dir = "Assets/IceRoom/";

    // Sum the four translated samples so that the field wraps across UV seams.
    static float Cloud(float u, float v, float frequency)
    {
        float x=11+u*frequency, y=21+v*frequency;
        return Mathf.Lerp(
            Mathf.Lerp(Mathf.PerlinNoise(x,y),Mathf.PerlinNoise(x-frequency,y),u),
            Mathf.Lerp(Mathf.PerlinNoise(x,y-frequency),Mathf.PerlinNoise(x-frequency,y-frequency),u),v);
    }

    static Color32[] Surface(bool floor)
    {
        var random=new System.Random(floor?317:823);
        var pixels=new Color32[Size*Size];
        for(int y=0;y<Size;y++)
        for(int x=0;x<Size;x++){
            float u=x/(float)Size,v=y/(float)Size;
            float grain=(float)random.NextDouble()-.5f;
            float large=Cloud(u,v,5)-.5f;
            float rough=Cloud(u,v,27)-.5f;
            if(floor){
                float l=.61f+.075f*large+.066f*rough+.058f*grain;
                pixels[y*Size+x]=new Color(l,l+.018f,l-.033f,.48f+.17f*rough);
            }else{
                // The skirting and tile cap hide the lowest part of the plaster.
                float edge=Mathf.Abs(v-.365f+large*.042f+rough*.023f);
                float water=Mathf.Exp(-edge*21)*Mathf.Clamp01(.56f+large+rough*.77f);
                float dirt=.13f*large+.07f*rough+.035f*grain-.32f*water;
                float worn=Mathf.Clamp01((large+rough+.16f*grain+.32f*water-.46f)*9);
                var paint=new Color(.84f+dirt,.795f+dirt,.679f+dirt,.14f);
                pixels[y*Size+x]=Color.Lerp(paint,new Color(.54f,.49f,.38f,.055f),worn);
            }
        }
        if(!floor)return pixels;
        var chips=new Color32[]{
            new Color32(216,206,174,174),new Color32(199,190,166,147),
            new Color32(95,110,96,118),new Color32(58,73,68,139),
            new Color32(159,101,75,155),new Color32(219,213,194,169)
        };
        for(int i=0;i<9600;i++){
            int x=random.Next(Size),y=random.Next(Size);
            float radius=.75f+3.45f*Mathf.Pow((float)random.NextDouble(),2);
            float theta=(float)random.NextDouble()*Mathf.PI;
            float c=Mathf.Cos(theta)/radius,s=Mathf.Sin(theta)/radius;
            float aspect=1+(float)random.NextDouble();
            var chip=chips[random.Next(chips.Length)];
            int extent=Mathf.CeilToInt(radius);
            for(int j=-extent;j<=extent;j++)
            for(int k=-extent;k<=extent;k++){
                float a=k*c+j*s,b=(j*c-k*s)*aspect;
                if(a*a+b*b>1 || a+.5f*b>.73f || b-.28f*a>.84f) continue;
                pixels[((y+j+Size)%Size)*Size+(x+k+Size)%Size]=chip;
            }
        }
        return pixels;
    }

    static void Apply(string key, bool floor)
    {
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Dir+key+".mat");
        string path=Dir+key+"Grain.png";
        if(!mat)throw new System.Exception("Missing material "+key);
        var current=mat.GetTexture("_BaseMap");
        if(current && AssetDatabase.GetAssetPath(current)!=path)
            throw new System.Exception("Keep custom surface on "+key);
        var texture=new Texture2D(Size,Size,TextureFormat.RGBA32,false);
        texture.SetPixels32(Surface(floor));
        texture.Apply();
        File.WriteAllBytes(path,texture.EncodeToPNG());
        Object.DestroyImmediate(texture);
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        var importer=(TextureImporter)AssetImporter.GetAtPath(path);
        importer.alphaIsTransparency=false;
        importer.wrapMode=TextureWrapMode.Repeat;
        importer.anisoLevel=4;
        importer.SaveAndReimport();
        mat.SetTexture("_BaseMap",AssetDatabase.LoadAssetAtPath<Texture2D>(path));
        mat.SetTextureScale("_BaseMap",Vector2.one*(floor?1/1.2f:.25f));
        mat.SetFloat("_SmoothnessTextureChannel",1);
        mat.EnableKeyword("_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A");
        mat.SetFloat("_Smoothness",1);
        mat.color=Color.white;
        EditorUtility.SetDirty(mat);
    }

    public static void Bake(){
        Apply("Terrazzo",true);
        Apply("Paint",false);
        AssetDatabase.SaveAssets();
    }
}
