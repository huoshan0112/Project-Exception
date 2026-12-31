using UnityEngine;

sealed partial class IceDistrict
{
    Material aggregate, oldGlass, dial, counter, house;
    Texture2D grain;

    void FerryMaterials(){
        // A shared, mipmapped field with embedded scales. No per-frame
        // uploads. Sampling across a wrap must not leave a tile seam.
        const int n=256;
        var pixels=new Color32[n*n];
        var random=new System.Random(371);
        var values=new byte[n*n];
        random.NextBytes(values);
        float Cell(int x,int y)=>values[(x&255)+((y&255)<<8)]*(1f/255);
        float Lattice(int x,int y,int width){
            int x0=x/width*width, y0=y/width*width;
            float u=(x-x0)/(float)width,v=(y-y0)/(float)width;
            u=u*u*(3-2*u); v=v*v*(3-2*v);
            return Mathf.Lerp(Mathf.Lerp(Cell(x0,y0),Cell(x0+width,y0),u),
                Mathf.Lerp(Cell(x0,y0+width),Cell(x0+width,y0+width),u),v);
        }
        for(int y=0;y<n;y++)for(int x=0;x<n;x++){
            float a=Lattice(x,y,4);
            float b=Lattice(x,y,16);
            float c=Lattice(x,y,64);
            pixels[x+n*y]=new Color32(values[x+n*y],(byte)((.72f*a+.28f*b)*255),
                                    (byte)((.62f*c+.38f*b)*255),255);
        }
        grain=new Texture2D(n,n,TextureFormat.RGBA32,true,true){
            name="Jiangwan aggregate",wrapMode=TextureWrapMode.Repeat,
            filterMode=FilterMode.Trilinear,anisoLevel=2
        };
        grain.SetPixels32(pixels);
        grain.Apply(true,true);
        aggregate=new Material(Resources.Load<Shader>("JiangwanRender"));
        oldGlass=new Material(Resources.Load<Shader>("JiangwanPane"));
        aggregate.SetTexture("_Grain",grain);
        // The old enamel is matte. Its dial shares the stone shader's
        // sampling and avoids the white glint of glossy table china.
        dial=new Material(aggregate);
        dial.SetColor("_BaseColor",new Color(.73f,.707f,.622f,1));
        oldGlass.SetTexture("_Grain",grain);
        counter=new Material(Resources.Load<Shader>("JiangwanCounter"));
        counter.SetTexture("_Grain",grain);
        house=new Material(Resources.Load<Shader>("JiangwanHouse"));
        house.SetTexture("_Grain",grain);
    }
    void ReleaseFerryMaterials(){
        if(grain)Object.Destroy(grain);
        if(aggregate)Object.Destroy(aggregate);
        if(oldGlass)Object.Destroy(oldGlass);
        if(dial)Object.Destroy(dial);
        if(counter)Object.Destroy(counter);
        if(house)Object.Destroy(house);
    }
}
