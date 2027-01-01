using System.Collections.Generic;
using UnityEngine;

// Distance meshes come from the same procedural coordinates as the high
// meshes. Reuse each renderer and its material, collider and shadow settings.
sealed class IceStreetDetail
{
    sealed class Pair
    {
        public MeshFilter filter;
        public Mesh near,far;
        public Bounds bounds;
        public int saving;
        public bool distant;
    }
    readonly List<Pair> parts=new List<Pair>();
    readonly Camera eye;
    public int Saved {get;private set;}
    public int Changes {get;private set;}
    public int MaxSaved {get;private set;}
    public int MinSaved {get;private set;}=int.MaxValue;

    // The shop used to be a solid volume joined to its neighbours by
    // material. Replacing just the high mesh would seal the entrance again
    // on the next distance switch. Both variants omit the same volume.
    static bool StreetGroup(string name){
        return name.StartsWith("Frontage_",System.StringComparison.Ordinal) ||
               name.StartsWith("Tenants_",System.StringComparison.Ordinal) ||
               name.StartsWith("Fascia_",System.StringComparison.Ordinal) ||
               name.StartsWith("FarBlocks_",System.StringComparison.Ordinal) ||
               name.StartsWith("Trees_",System.StringComparison.Ordinal);
    }

    static HashSet<string> InstallStudioStreet(Transform shop){
        var walls=Resources.Load<GameObject>("StudioStreet");
        if(!walls)throw new System.InvalidOperationException("Missing StudioStreet");
        int replaced=0,oldCount=0,newCount=0;
        var north=new HashSet<string>();
        Transform parent=null;
        foreach(var part in shop.GetComponentsInChildren<MeshFilter>()){
            bool backdrop=part.name.StartsWith("StreetBackdrop_",System.StringComparison.Ordinal);
            if(!StreetGroup(part.name) && !backdrop)continue;
            var target=walls.transform.Find(part.name);
            if(backdrop){
                if(!target)continue;
                parent=part.transform.parent;
                north.Add(part.name);
                oldCount+=(int)part.sharedMesh.GetIndexCount(0)/3;
                newCount+=(int)target.GetComponent<MeshFilter>().sharedMesh.GetIndexCount(0)/3;
            }
            if(target){
                part.sharedMesh=target.GetComponent<MeshFilter>().sharedMesh;
                replaced++;
            }else{
                // Some finishes appeared only on the former display prints.
                part.GetComponent<MeshRenderer>().enabled=false;
            }
        }
        // The service bench is its own small LOD pair. Other north-side
        // meshes replace the original groups, including the old solid bay.
        var bench=walls.transform.Find("Watch_Wood");
        var homes=walls.transform.Find("Homes_Paint");
        if(!parent || !bench || !homes || north.Count!=18 || replaced+2!=walls.GetComponentsInChildren<MeshFilter>().Length)
            throw new System.InvalidOperationException("Studio frontage mismatch "+north.Count+" "+replaced);
        var bay=Object.Instantiate(bench,parent,false);
        bay.name=bench.name;
        var bounds=bay.GetComponent<MeshRenderer>().bounds;
        if(Mathf.Abs(bounds.max.z+14.202f)>.055f || Mathf.Abs(bounds.center.x+4.14f)>.04f || bounds.size.z<4.7f)
            throw new System.InvalidOperationException("Misaligned watch shop "+bounds);
        var upper=Object.Instantiate(homes,parent,false);
        upper.name=homes.name;
        var limits=upper.GetComponent<MeshRenderer>().bounds;
        if(limits.max.z> -14.4f || limits.min.y<0 || limits.max.y<15 || limits.size.x<12)
            throw new System.InvalidOperationException("North terrace "+limits);
        Debug.Log($"ICE_NORTH_BAYS {north.Count} {oldCount} {newCount}");
        return north;
    }

    public IceStreetDetail(Transform shop,Camera camera){
        eye=camera;
        var args=System.Environment.GetCommandLineArgs();
        bool review=System.Array.IndexOf(args,"-iceReview")>=0;
        bool studio=System.Array.IndexOf(args,"-iceFerry")>=0;
        var north=studio?InstallStudioStreet(shop):null;
        if(review && System.Array.IndexOf(args,"-iceFullGeometry")>=0)return;
        var model=Resources.Load<GameObject>("IceDistance");
        if(!model){
            Debug.LogError("Missing IceDistance");
            return;
        }
        var meshes=new Dictionary<string,Mesh>();
        foreach(var target in model.GetComponentsInChildren<MeshFilter>())
            if(!studio || (!StreetGroup(target.name) && !north.Contains(target.name)))
                meshes.Add(target.name,target.sharedMesh);
        if(studio){
            var alternate=Resources.Load<GameObject>("StudioStreetLow");
            if(!alternate)throw new System.InvalidOperationException("Missing StudioStreetLow");
            foreach(var target in alternate.GetComponentsInChildren<MeshFilter>())
                meshes.Add(target.name,target.sharedMesh);
        }
        int count=0,before=0,after=0;
        foreach(var part in shop.GetComponentsInChildren<MeshFilter>()){
            if(!meshes.TryGetValue(part.name,out var far))continue;
            count++;
            var renderer=part.GetComponent<MeshRenderer>();
            var near=part.sharedMesh;
            if(!renderer || renderer.isPartOfStaticBatch || near.subMeshCount!=1 || far.subMeshCount!=1)continue;
            var a=near.bounds;
            var b=far.bounds;
            if((a.min-b.min).magnitude>.012f || (a.max-b.max).magnitude>.012f){
                Debug.LogError("Check IceDistance bounds "+part.name+" "+a+" "+b);
                continue;
            }
            int high=(int)near.GetIndexCount(0)/3,low=(int)far.GetIndexCount(0)/3;
            if(high<=low)continue;
            before+=high;
            after+=low;
            parts.Add(new Pair{filter=part,near=near,far=far,bounds=renderer.bounds,saving=high-low});
        }
        if(review)Debug.Log($"ICE_DETAIL {count} {meshes.Count} {parts.Count} {before} {after}");
    }

    public void Select(){
        // A 7 mm bevel projects to at most 0.7 px at entry. Use the nearest
        // bound, not the centre of the entire row of shops. Restore before
        // the same bevel grows to 0.85 px, including on a narrow lens.
        float limit=.005f*eye.pixelHeight/Mathf.Tan(.5f*eye.fieldOfView*Mathf.Deg2Rad);
        Vector3 position=eye.transform.position;
        foreach(var part in parts){
            float threshold=part.distant?.83f*limit:limit;
            bool distant=part.bounds.SqrDistance(position)>threshold*threshold;
            if(distant==part.distant)continue;
            part.distant=distant;
            part.filter.sharedMesh=distant?part.far:part.near;
            Saved+=distant?part.saving:-part.saving;
            Changes++;
        }
        MaxSaved=Mathf.Max(MaxSaved,Saved);
        MinSaved=Mathf.Min(MinSaved,Saved);
    }

    public void Restore(){
        foreach(var part in parts)if(part.distant && part.filter)part.filter.sharedMesh=part.near;
    }
}
