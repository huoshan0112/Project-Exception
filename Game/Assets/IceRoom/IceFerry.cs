using System;
using UnityEngine;

// The existing J3 layout stays available for like-for-like measurements.
// The new block replaces its lane and quay, never both pieces of terrain.
sealed partial class IceDistrict
{
    Material plaster, panes;
    void AttachBlock(GameObject model,string kind){
        int faces=0,collision=0;
        foreach(var r in model.GetComponentsInChildren<MeshRenderer>()){
            var mesh=r.GetComponent<MeshFilter>().sharedMesh;
            if(r.name=="Ferry_Collision"){
                r.enabled=false;
                r.gameObject.AddComponent<MeshCollider>().sharedMesh=mesh;
                collision=(int)mesh.GetIndexCount(0)/3;
            }else{
                var finish=r.name.Split('_')[1];
                if(r.name=="Shop_Counter"){
                    if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                        throw new InvalidOperationException("Missing stall colours");
                    r.sharedMaterial=counter;
                    Debug.Log($"ICE_COUNTER {mesh.GetIndexCount(0)/3}");
                }else if(r.name=="Lab_Paint"){
                    BindRoom(r,mesh);
                }else if(r.name=="Album_Porcelain"){
                    BindPrints(r,mesh);
                }else if(r.name=="HighStreet_Stone" || r.name=="LowerMarket_Stone" || r.name=="CurvedSteps_Stone"){
                    if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0))
                        throw new InvalidOperationException("Missing street UVs "+r.name);
                    r.sharedMaterial=paving;
                }else if(r.name=="Freight_Wood"){
                    if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                        throw new InvalidOperationException("Missing freight finishes");
                    r.sharedMaterial=house;
                    Debug.Log($"ICE_FREIGHT {mesh.GetIndexCount(0)/3}");
                }else if(r.name=="Quay_Wood"){
                    if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                        throw new InvalidOperationException("Missing quay finishes");
                    r.sharedMaterial=house;
                    Debug.Log($"ICE_QUAY {mesh.GetIndexCount(0)/3}");
                }else if(r.name=="PhotoFront_Wood"){
                    if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                        throw new InvalidOperationException("Missing daylight loft colours");
                    r.sharedMaterial=house;
                    Debug.Log($"ICE_LOFT {mesh.GetIndexCount(0)/3}");
                }else if(r.name=="Court_Wood"){
                    if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                        throw new InvalidOperationException("Missing court surface");
                    r.sharedMaterial=court[0];
                    Debug.Log($"ICE_COURT {mesh.GetIndexCount(0)/3}");
                }else if(r.name=="TeaShell_Terrazzo")r.sharedMaterial=court[1];
                else if(r.name=="TeaShell_Plaster")r.sharedMaterial=court[2];
                else if(r.name=="TeaShell_Wood" || r.name=="UpperTea_Wood")r.sharedMaterial=court[3];
                else if(r.name=="TeaShell_Jade")r.sharedMaterial=steel;
                else if(r.name=="Fig_Bark")r.sharedMaterial=bark;
                else if(r.name=="Fig_Leaf"){
                    if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                        throw new InvalidOperationException("Missing fig leaf colours");
                    r.sharedMaterial=leaves;
                    Debug.Log($"ICE_FIG {mesh.GetIndexCount(0)/3}");
                }else if(r.name=="Clock_Porcelain")r.sharedMaterial=dial;
                else if(kind=="FERRY" && finish=="Jade" &&
                        (r.name=="Bow_Jade" || r.name=="FerryTrim_Jade" ||
                         r.name=="WestPlatform_Jade" || r.name=="CurvedSteps_Jade"))r.sharedMaterial=steel;
                else if(finish=="Glass"){
                    r.sharedMaterial=kind=="FERRY"?oldGlass:panes;
                    r.shadowCastingMode=UnityEngine.Rendering.ShadowCastingMode.Off;
                }else if(kind=="FERRY" &&
                    ((r.name.StartsWith("Bow_",StringComparison.Ordinal) && finish=="Paint") ||
                     finish.StartsWith("Plaster",StringComparison.Ordinal)))r.sharedMaterial=aggregate;
                else if(finish.StartsWith("Plaster",StringComparison.Ordinal))r.sharedMaterial=plaster;
                else r.sharedMaterial=finishes[finish];
                if(kind=="TEA" || kind=="STUDIO")RegisterRoomPiece(r,mesh);
                faces+=(int)mesh.GetIndexCount(0)/3;
            }
        }
        if(collision==0)throw new InvalidOperationException("No collision surface in "+kind);
        Debug.Log($"ICE_{kind}_MESH {faces} {collision}");
    }
    void Ferry(Transform shop){
        FerryMaterials();
        // IceStreetDetail has already replaced the street meshes on the
        // shop. Keep two renderers for all three trees, using the same
        // foliage and bark as the public quay, independent of nearby shops.
        int trees=0;
        int treeParts=0, fronts=0;
        foreach(var r in shop.GetComponentsInChildren<MeshRenderer>()){
            if(r.name=="Homes_Paint" || r.name=="StreetBackdrop_Ink" || r.name=="StreetBackdrop_WarmPane"){
                var upper=r.GetComponent<MeshFilter>().sharedMesh;
                if(!upper.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                    throw new InvalidOperationException("Missing north pigments "+r.name);
                r.sharedMaterial=house;
                if(r.name=="Homes_Paint")Debug.Log($"ICE_HOMES {upper.GetIndexCount(0)/3}");
                continue;
            }
            // Drain bars, utility lids and the street lamp struts are
            // weathered iron. Polished kitchen chrome made the thin bars
            // alternate between sky white and black at grazing angles.
            if(r.name=="Pavement_Chrome" && !(Array.IndexOf(Environment.GetCommandLineArgs(),"-iceReview")>=0 &&
                Array.IndexOf(Environment.GetCommandLineArgs(),"-iceObjectStudy")>=0)){
                r.sharedMaterial=steel;
                continue;
            }
            if(r.name=="Watch_Wood"){
                var bench=r.GetComponent<MeshFilter>().sharedMesh;
                if(!bench.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color))
                    throw new InvalidOperationException("Unpainted watch shop");
                r.sharedMaterial=house;
                Debug.Log($"ICE_BENCH {bench.GetIndexCount(0)/3}");
                continue;
            }
            if(r.name.StartsWith("Frontage_",StringComparison.Ordinal) ||
               r.name.StartsWith("FarBlocks_",StringComparison.Ordinal) ||
               r.name=="Trees_Lime" || r.name=="Trees_Tea"){
                var front=r.GetComponent<MeshFilter>().sharedMesh;
                if(r.enabled && front.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color)){
                    r.sharedMaterial=house;
                    fronts++;
                }
                continue;
            }
            if(r.name!="Trees_Bark" && r.name!="Trees_Leaf")continue;
            var mesh=r.GetComponent<MeshFilter>().sharedMesh;
            if(!mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.Color) ||
               !mesh.HasVertexAttribute(UnityEngine.Rendering.VertexAttribute.TexCoord0))
                throw new InvalidOperationException("Missing avenue UV or colour "+r.name);
            treeParts|=r.name=="Trees_Bark"?1:2;
            r.sharedMaterial=r.name=="Trees_Bark"?bark:leaves;
            trees+=(int)mesh.GetIndexCount(0)/3;
        }
        if(treeParts!=3 || trees<=0 || trees>=71000)throw new InvalidOperationException("Street tree geometry "+trees);
        if(fronts<10)throw new InvalidOperationException("Unpainted shop fronts "+fronts);
        Debug.Log($"ICE_AVENUE {trees} {fronts}");
        plaster=new Material(finishes["Paint"]);
        plaster.SetColor("_BaseColor",new Color(.88f,.827f,.727f,1));
        plaster.SetFloat("_Smoothness",.207f);
        panes=new Material(finishes["Paint"]);
        panes.SetColor("_BaseColor",new Color(.26f,.48f,.46f,.23f));
        panes.SetFloat("_Surface",1);
        panes.SetFloat("_SrcBlend",(int)UnityEngine.Rendering.BlendMode.SrcAlpha);
        panes.SetFloat("_DstBlend",(int)UnityEngine.Rendering.BlendMode.OneMinusSrcAlpha);
        panes.SetFloat("_ZWrite",0);
        panes.SetFloat("_Cull",0);
        panes.SetFloat("_Smoothness",.76f);
        panes.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
        panes.SetOverrideTag("RenderType","Transparent");
        panes.renderQueue=3000;
        Flush();
        // The secondary street export leaves the ferry corner clear and
        // retains the cross-street wall, poles and the wires above the road.
        var prefab=Resources.Load<GameObject>("JiangwanFerry");
        if(!prefab)throw new InvalidOperationException("Missing JiangwanFerry");
        var model=UnityEngine.Object.Instantiate(prefab,root,false);
        var clock=model.transform.Find("Clock_Porcelain").GetComponent<MeshRenderer>();
        if(clock.bounds.center.z<0)model.transform.Rotate(Vector3.up,180,Space.World);
        if(Vector3.Distance(clock.bounds.center,new Vector3(24.6f,5.32f,28.685f))>.035f)
            throw new InvalidOperationException("Ferry scale or axes "+clock.bounds);
        AttachBlock(model,"FERRY");
        // All four original planar cameras are on the other side of
        // the arcade blocks. Use their existing secondary exclusion layer.
        // Only the renderers move layers, never the walkable mesh collider.
        foreach(var r in model.GetComponentsInChildren<MeshRenderer>())
            if(r.enabled){
                r.gameObject.layer=4;
                RegisterPier(r);
            }
        TeaRoom(shop,model.transform.localRotation);
        Studio(model.transform.localRotation);
        Cell("West arcade");
        Label("修 表   ·   换 带",-3.552f,2.409f,-15.436f,.121f,180);
        Label("蛋 挞    ·    鸡 仔 饼    ·    莲 蓉 酥",-7.591f,1.681f,-15.461f,.112f,180);
        Label("现 烤 出 炉",-9.308f,2.352f,-15.554f,.142f,180);
        Label("桥  西  缝  补",-17.592f,3.466f,-2.51f,.347f);
        Cell("Dispatch boards");
        string[] trades={"钟 表 修 理","时 令 鲜 果","渡 口 早 点"};
        for(int i=0;i<trades.Length;i++)
            Label(trades[i],29.976f,-1.066f,35.95f+3.876f*i,.208f,-90);
        string[] fruit={"柑","莲雾","青枣"};
        for(int i=0;i<fruit.Length;i++)
            Label(fruit[i],31.581f,-2.277f,38.874f+.818f*i,.067f,-90);
        Label("江 湾 轮 渡",19.299f,3.137f,39.52f,.236f,90);
        Label("江 湾 货 运 站",42.742f,1.061f,10.887f,.239f,90);
        Label("零  担  收  件",30.41f,1.304f,13.093f,.195f);
        Label("托  运",36.86f,1.378f,13.264f,.177f);
        string[] windows={"问  询","市  区","南  涌","江  湾","寄  存"};
        for(int i=0;i<5;i++)
            Label(windows[i],24.6f+(2-i)*1.86f,-.766f,34.061f,.271f,180);
        string[] boards={"船  期","临  时  调  度","行  李  寄  存"};
        string[] lines={"上行    08  15\n下行    08  40","东栈桥    检修\n请走西栈桥","凭票领取\n当日有效"};
        for(int i=0;i<3;i++){
            Label(boards[i],19.989f,-1.098f,38.71f+i*3.12f,.169f,-90);
            Label(lines[i],19.987f,-1.68f,38.71f+i*3.12f,.133f,-90);
        }
        for(int i=1;i<=12;i++){
            float theta=i*Mathf.PI/6;
            var digit=sign(i.ToString(),24.6f+.843f*Mathf.Sin(theta),5.32f+.843f*Mathf.Cos(theta),28.629f,.226f);
            digit.color=new Color(.116f,.171f,.155f);
            digit.transform.SetParent(cell.transform,true);
        }
        foreach(var r in cell.GetComponentsInChildren<Renderer>())r.gameObject.layer=4;
        Cell("Navigation channel");
        river=cell;
        Box("River",27,-5.05f,104,230,.19f,102);
        finishes["River"].SetFloat("_Jiangwan",1);
        Bank();
    }
}
