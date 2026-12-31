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

    // Four sleeves share an atlas. The front carries a citrus slice, a
    // camellia sprig or a sun over water. Side copy falls away around the tin.
    static Color Wrapper(float u,float v,float grain){
        int index=(int)(v*4);
        float x=(u-.5f)*4.3f,y=Mathf.Repeat(v*4,1)-.5f;
        float a=Mathf.Abs(x), b=Mathf.Abs(y);
        var paper=new Color(.952f,.856f,.633f);
        var red=new Color(.716f,.157f,.083f);
        var green=new Color(.071f,.331f,.266f);
        var blue=new Color(.076f,.221f,.339f);
        var gold=new Color(.898f,.572f,.21f);
        Color ink=index==0?green:index==1?red:index==2?blue:gold;
        Color ground=index==3?red:index==2?green:paper;
        Color c=ground;
        if(b>.379f || b>.313f && b<.336f)c=ink;
        if(b>.405f && b<.425f)c=paper;
        if(a>.54f && a<1.33f && b<.27f){
            int row=Mathf.FloorToInt((y+.27f)*15);
            if(Mathf.Repeat((y+.27f)*15,1)<.31f && a<1.256f+.067f*Mathf.Cos(row*7))
                c=index<2?ink:paper;
            if(b>.204f && x<0)c=ink;
        }
        if(a>1.46f && a<1.94f && b<.2f)
            c=Mathf.Sin(x*197)+.5f*Mathf.Cos(x*318)>0?blue:paper;
        float d=Mathf.Sqrt(x*x+y*y);
        if(d<.32f)c=ink;
        if(d<.291f && d>.273f)c=paper;
        if(index==0 || index==2){
            if(d<.244f)c=paper;
            float wave=y+.012f*Mathf.Sin(44*x);
            if(d<.233f && (wave<-.062f && Mathf.Repeat(wave*17,1)<.54f))c=ink;
            if(x*x+(y-.06f)*(y-.06f)<.011f)c=red;
        }else{
            float petals=Mathf.Cos(8*Mathf.Atan2(y,x));
            if(d<.241f)c=paper;
            if(d<.216f && d>.042f && petals<.92f)c=index==1?gold:red;
        }
        float f=1+grain*.079f;
        return new Color(c.r*f,c.g*f,c.b*f,.323f+.065f*grain);
    }

    // World-metre UVs. Keep the height field periodic so the normals at a
    // material seam are the same as those inside a tile.
    static void WorkSurface(string key)
    {
        bool metal=key=="Chrome", glaze=key=="Glaze", road=key=="Road";
        var mat=AssetDatabase.LoadAssetAtPath<Material>(Dir+key+".mat");
        if(!mat)throw new System.Exception("Missing "+key);
        var pixels=new Color32[Size*Size];
        var height=new float[pixels.Length];
        var random=new System.Random(metal?89:glaze?203:633);
        for(int j=0;j<Size;j++){
            float striation=(float)random.NextDouble()-.5f;
            for(int i=0;i<Size;i++){
                int k=j*Size+i;
                float u=(i+.5f)/Size,v=(j+.5f)/Size;
                float grain=(float)random.NextDouble()-.5f;
                float cloud=Cloud(u,v,5)-.5f, detail=Cloud(u,v,37)-.5f;
                if(key=="Terracotta"){
                    float clay=.616f+.165f*cloud+.09f*detail+.085f*grain+.042f*striation;
                    pixels[k]=new Color(clay,clay*.547f,clay*.358f,.189f+.133f*detail);
                    height[k]=.108f*grain+.074f*striation+.084f*detail;
                }else if(key=="Frond"){
                    float r=Mathf.Abs(u-.5f)*2;
                    float ribs=Mathf.Pow(Mathf.Abs(Mathf.Cos(81*v-8*r+3*cloud)),14);
                    float mid=Mathf.Exp(-r*41);
                    float jade=.34f+.21f*v+.054f*r+.185f*cloud+.106f*detail+.046f*grain;
                    jade-=.038f*ribs;
                    pixels[k]=new Color(jade*.527f+mid*.31f,jade+.245f*mid,
                        jade*.425f+.083f*mid,.35f+detail*.18f);
                    height[k]=.31f*mid+.021f*grain-.107f*ribs;
                }else if(key=="Muslin"){
                    float welt=Mathf.Cos(u*2*Mathf.PI*112)*Mathf.Cos(v*2*Mathf.PI*84);
                    float stain=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.44f,.85f,
                        v+.125f*cloud+.044f*detail+.024f*grain));
                    var baseCloth=Color.Lerp(new Color(.45f,.197f,.072f,.32f),
                        new Color(.936f,.838f,.671f,.22f),stain);
                    pixels[k]=baseCloth*(.916f+.16f*cloud+.12f*detail+.081f*grain+.042f*welt);
                    height[k]=.092f*welt+.089f*grain+.1f*detail;
                }else if(key=="Confection"){
                    // Left island is a cut lime. Right island is the egg custard.
                    float x=(u-(u<.5f?.25f:.75f))/.231f;
                    float y=(v-.5f)/.462f;
                    float r=Mathf.Sqrt(x*x+y*y);
                    if(u<.5f){
                        float a=Mathf.Atan2(y,x);
                        float p=9*a+.43f*Mathf.Cos(4*a)+.36f*Mathf.Sin(5*r)+.207f*detail;
                        float rib=Mathf.Abs(Mathf.Sin(p*.5f));
                        float white=1-Mathf.SmoothStep(0,1,Mathf.InverseLerp(.033f,.115f,rib*r));
                        float rind=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.9f,.998f,r+.055f*detail));
                        float cells=Cloud(u*2.13f,v*1.1f,45);
                        float pulp=.64f+.39f*cells+.18f*grain+.12f*cloud+.09f*Mathf.Sin(12*p+5*detail);
                        var fruit=new Color(.9f*pulp,.962f*pulp,.275f+.421f*cells,.74f-.14f*grain);
                        pixels[k]=Color.Lerp(fruit,new Color(1,.995f,.766f,.39f),Mathf.Max(white,rind));
                        height[k]=.344f*cells+.081f*grain+.34f*white-.28f*rind;
                    }else{
                        float skin=Cloud(u*2,v,17)+.16f*detail+.047f*grain;
                        float caramel=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.705f,.89f,skin+.075f*r));
                        float light=.92f+.086f*cloud+.084f*detail+.033f*grain;
                        var custard=new Color(1,.816f*light,.382f*light,.71f+.076f*detail);
                        pixels[k]=Color.Lerp(custard,new Color(.594f,.184f,.061f,.543f),caramel);
                        height[k]=.055f*detail-.26f*caramel+.021f*grain;
                    }
                }else if(key=="Crust"){
                    float x=(u-.5f)/.445f,y=(v-.5f)/.445f;
                    float radial=Mathf.Sqrt(x*x+y*y);
                    float score=Mathf.Abs(Mathf.Cos(5.92f*(x+y)+.26f*Mathf.Sin(7*y))*
                                          Mathf.Cos(5.92f*(x-y)+.31f*Mathf.Cos(6*x)));
                    float cracks=Mathf.Exp(-score*18);
                    float baked=Mathf.Clamp01(.18f+.38f*score+.54f*cloud+.37f*detail+.22f*grain
                        +Mathf.SmoothStep(0,.5f,Mathf.InverseLerp(.66f,1,radial))-.39f*cracks);
                    var gold=Color.Lerp(new Color(.986f,.775f,.388f,.22f),
                        new Color(.593f,.189f,.046f,.36f),baked);
                    pixels[k]=gold*(1+.168f*grain);
                    height[k]=.29f*grain+.58f*detail-.46f*cracks;
                }else if(key=="Print"){
                    pixels[k]=Wrapper(u,v,grain);
                    height[k]=.028f*grain;
                }else if(key=="Cotton" || key=="Jade" || key=="Porcelain" || key=="Rose"){
                    // Fitted paint, metal enamel and fired glaze get different gloss.
                    float pitting=Mathf.Max(0,detail+grain*.26f-.259f);
                    float tint=.916f+.116f*cloud+.058f*detail+.049f*grain-.42f*pitting;
                    float gloss=key=="Porcelain"?.74f:key=="Cotton"?.39f:key=="Jade"?.53f:.46f;
                    pixels[k]=new Color(tint,tint,tint,gloss+.19f*cloud+.137f*detail+.091f*grain-.43f*pitting);
                    height[k]=(.028f*grain+.045f*detail-.179f*pitting)*(key=="Porcelain"?.46f:1);
                }else if(key=="Bark"){
                    float ridges=Cloud(Mathf.Repeat(9*u+.161f*cloud,1),v,5)-.5f;
                    float c=.379f+.19f*ridges+.191f*cloud+.131f*grain+.093f*detail;
                    pixels[k]=new Color(c,c*.894f,c*.743f,.118f);
                    height[k]=ridges*.576f+.156f*detail+.118f*grain;
                }else if(key=="Shutter"){
                    float t=Mathf.Repeat(v*12,1);
                    float seam=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.026f,.126f,Mathf.Min(t,1-t)));
                    float c=.258f+seam*(.267f+.054f*t)+.071f*cloud+.042f*grain;
                    pixels[k]=new Color(c*.889f,c*.981f,c,.359f+.145f*cloud);
                    height[k]=seam*(.665f+.62f*t)+.013f*grain;
                }else if(road){
                    float c=.282f+.121f*cloud+.11f*detail+.146f*grain;
                    if(grain>.438f)c+=.104f;
                    pixels[k]=new Color(c*.926f,c*.963f,c,.13f+.17f*grain+.058f*detail);
                    height[k]=.217f*grain+.189f*detail;
                }else if(metal){
                    float streak=striation*(.84f+.38f*cloud)+.48f*grain;
                    float tone=.745f+.11f*cloud+.074f*streak;
                    pixels[k]=new Color(tone*.96f,tone,tone*1.018f,
                        .716f+.22f*streak-.19f*detail);
                    height[k]=.065f*streak+.06f*detail;
                }else if(glaze){
                    // Four 25 cm tiles per axis. A sunken joint, rolled edge
                    // and gently warped centre break up the reflected window.
                    float du=Mathf.Abs(Mathf.Repeat(u*4,1)-.5f);
                    float dv=Mathf.Abs(Mathf.Repeat(v*4,1)-.5f);
                    float d=.5f-Mathf.Max(du,dv)+.004f*detail;
                    float face=Mathf.SmoothStep(0,1,Mathf.InverseLerp(.004f,.013f,d));
                    float edge=Mathf.SmoothStep(0,1,Mathf.InverseLerp(0,.027f,d));
                    float tile=Mathf.Sin(Mathf.Floor(u*4)*37+Mathf.Floor(v*4)*15);
                    float c=.86f+.042f*tile+.059f*cloud+.033f*detail;
                    var joint=new Color(.43f,.422f,.37f,.075f)*(.92f+grain*.19f+cloud*.3f);
                    pixels[k]=Color.Lerp(joint,new Color(c*1.02f,c,c*.916f,.63f+.12f*cloud),face);
                    height[k]=.56f*edge+.06f*detail+.54f*cloud+.17f*(1-face)*grain;
                }else{
                    float ripple=Cloud(u+.094f*cloud,v+.038f*detail,8)-.5f;
                    float line=Mathf.Abs(cloud+.215f*ripple+.072f*detail);
                    float vein=Mathf.Exp(-line*66);
                    float inclusions=(.057f*vein+.045f*Mathf.Exp(-line*19))*(.78f+ripple);
                    float stone=.81f+.115f*cloud+.092f*ripple+.077f*detail+.04f*grain-inclusions;
                    pixels[k]=new Color(stone*1.018f,stone,stone*.932f,
                        .554f+.16f*cloud+.155f*ripple+.067f*grain-.055f*vein);
                    height[k]=.021f*grain+.043f*detail-.048f*vein;
                }
            }
        }
        var normals=new Color32[pixels.Length];
        for(int j=0;j<Size;j++)
        for(int i=0;i<Size;i++){
            float dx=height[j*Size+(i+Size-1)%Size]-height[j*Size+(i+1)%Size];
            float dy=height[((j+Size-1)%Size)*Size+i]-height[((j+1)%Size)*Size+i];
            Vector3 n=new Vector3(dx,dy,1).normalized;
            normals[j*Size+i]=new Color(n.x*.5f+.5f,n.y*.5f+.5f,n.z*.5f+.5f,1);
        }
        SetMap(mat,"_BaseMap",key+"Finish",pixels,false);
        SetMap(mat,"_BumpMap",key+"Normal",normals,true);
        mat.SetFloat("_Metallic",metal?.91f:key=="Shutter"?.43f:0);
        mat.SetFloat("_SmoothnessTextureChannel",1);
        mat.SetFloat("_Smoothness",1);
        mat.SetFloat("_BumpScale",1);
        mat.EnableKeyword("_NORMALMAP");
        mat.EnableKeyword("_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A");
        mat.SetTextureScale("_BaseMap",Vector2.one*(metal?2:road?.438f:key=="Spar"?.64f:1));
        if(key!="Cotton" && key!="Jade" && key!="Rose" && key!="Porcelain")
            mat.color=Color.white;
        EditorUtility.SetDirty(mat);
    }

    static void SetMap(Material mat,string slot,string name,Color32[] pixels,bool normal)
    {
        string path=Dir+name+".png";
        var current=mat.GetTexture(slot);
        if(current && AssetDatabase.GetAssetPath(current)!=path)
            throw new System.Exception("Keep custom "+slot+" on "+mat.name);
        var texture=new Texture2D(Size,Size,TextureFormat.RGBA32,false,normal);
        texture.SetPixels32(pixels);
        texture.Apply();
        File.WriteAllBytes(path,texture.EncodeToPNG());
        Object.DestroyImmediate(texture);
        AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);
        var importer=(TextureImporter)AssetImporter.GetAtPath(path);
        importer.textureType=normal?TextureImporterType.NormalMap:TextureImporterType.Default;
        importer.sRGBTexture=!normal;
        importer.alphaIsTransparency=false;
        importer.wrapMode=TextureWrapMode.Repeat;
        importer.filterMode=FilterMode.Trilinear;
        importer.anisoLevel=8;
        importer.SaveAndReimport();
        mat.SetTexture(slot,AssetDatabase.LoadAssetAtPath<Texture2D>(path));
    }

    public static void Bake(){
        foreach(var key in new[]{"Glaze","Spar","Chrome","Road","Shutter","Bark","Terracotta","Frond","Crust","Print","Cotton","Jade","Porcelain","Rose","Confection","Muslin"}) WorkSurface(key);
        Apply("Terrazzo",true);
        Apply("Paint",false);
        string path=Dir+"IceOcclusion.png";
        var data=AssetImporter.GetAtPath(path) as TextureImporter;
        if(!data)throw new System.Exception("Regenerate IceOcclusion.png with the matching Blender geometry");
        data.sRGBTexture=false;
        data.textureCompression=TextureImporterCompression.Uncompressed;
        data.wrapMode=TextureWrapMode.Clamp;
        data.filterMode=FilterMode.Trilinear;
        data.anisoLevel=4;
        data.mipmapEnabled=true;
        data.SaveAndReimport();
        var contacts=AssetDatabase.LoadAssetAtPath<Material>(Dir+"Contact.mat");
        var map=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        if(!contacts || !map || map.width!=512 || map.height!=512)
            throw new System.Exception("Missing ice room contact data");
        contacts.SetTexture("_Occlusion",map);
        contacts.SetFloat("_BakedStrength",1);
        EditorUtility.SetDirty(contacts);
        AssetDatabase.SaveAssets();
        AssetDatabase.ImportAsset(Dir+"Contact.mat",ImportAssetOptions.ForceSynchronousImport);
        contacts=AssetDatabase.LoadAssetAtPath<Material>(Dir+"Contact.mat");
        if(AssetDatabase.GetAssetPath(contacts.GetTexture("_Occlusion"))!=path)
            throw new System.Exception("Stationary visibility missing from saved material");
    }
}
