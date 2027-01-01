// Run only in the disposable P0 editor project. No scene or project-wide changes.
using System;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEngine;

public sealed class NanhuiProcessor : AssetPostprocessor
{
    void OnPreprocessModel()
    {
        if (!assetPath.StartsWith("Assets/P0/")) return;
        var imp=(ModelImporter)assetImporter;
        imp.generateSecondaryUV=true;
        imp.importAnimation=false;
        imp.importCameras=false;
        imp.importLights=false;
        imp.materialImportMode=ModelImporterMaterialImportMode.ImportStandard;
    }

    void OnPreprocessTexture()
    {
        if (!assetPath.StartsWith("Assets/P0/")) return;
        var imp=(TextureImporter)assetImporter;
        if (assetPath.Contains("_nor_gl")) imp.textureType=TextureImporterType.NormalMap;
        imp.sRGBTexture=assetPath.Contains("Diffuse") || assetPath.Contains("_diff_") || assetPath.Contains("emissive");
        imp.mipmapEnabled=true;
        imp.anisoLevel=4;
        imp.maxTextureSize=1024;
    }
}

public static class NanhuiImport
{
    public static void Check()
    {
        var report=new StringBuilder("FBX,faces,slots,width_m,height_m,uv2\n");
        if (Shader.Find("Universal Render Pipeline/Lit")==null) throw new Exception("Missing URP");
        foreach (var name in new[]{"Service_LOD0","Service_LOD1","Pavement","CounterProps","CounterLite"})
        {
            string path="Assets/P0/"+name+".fbx";
            AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceUpdate);
            var obj=AssetDatabase.LoadAssetAtPath<GameObject>(path);
            var meshes=obj.GetComponentsInChildren<MeshFilter>();
            if (meshes.Length!=1) throw new Exception(name+" mesh count");
            var mesh=meshes[0].sharedMesh;
            var size=meshes[0].GetComponent<Renderer>().bounds.size;
            if (mesh.uv.Length!=mesh.vertexCount || mesh.uv2.Length!=mesh.vertexCount ||
                mesh.normals.Length!=mesh.vertexCount || mesh.tangents.Length!=mesh.vertexCount ||
                (name.StartsWith("Service") && (Mathf.Abs(size.x-4.67f)>.01f || size.y<3.5f || size.y>3.8f)))
                throw new Exception(name+" wrong scale, normals, tangents or UV "+size);
            report.AppendFormat(System.Globalization.CultureInfo.InvariantCulture,
                "{0},{1},{2},{3:F3},{4:F3},yes\n",name,mesh.triangles.Length/3,mesh.subMeshCount,size.x,size.y);
        }
        int count=0;
        foreach (string id in AssetDatabase.FindAssets("t:Texture2D",new[]{"Assets/P0"}))
        {
            var path=AssetDatabase.GUIDToAssetPath(id);
            AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceUpdate);
            var t=AssetDatabase.LoadAssetAtPath<Texture2D>(path);
            var imp=(TextureImporter)AssetImporter.GetAtPath(path);
            if (t.mipmapCount<2 || t.width>1024 || t.height>1024 ||
                (path.Contains("_nor_gl") && imp.textureType!=TextureImporterType.NormalMap) ||
                ((path.Contains("Rough") || path.Contains("_arm_")) && imp.sRGBTexture))
                throw new Exception(path);
            count++;
        }
        if (count<27) throw new Exception("Missing PBR files "+count);
        File.WriteAllText("import.csv",report.ToString());
        Debug.Log("NANHUI_IMPORT_OK "+count);
    }
}
