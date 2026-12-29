using UnityEngine;
using UnityEngine.InputSystem;
using ProjectException;

namespace NightBridge
{
    public sealed partial class NightBridgeLab
    {
        float pitch=14, cameraDistance, stride;
        bool aiming;
        Transform focus;
        BridgeSession forecast;
        Selection previewed;
        Clearance lastProbe;
        string prediction="";
        int effectiveAction=-1;

        void Orbit(Vector2 pixels)
        {
            view.Look(pixels.x*.0034f);
            pitch=Mathf.Clamp(pitch-pixels.y*.16f,-9,51);
        }

        void PositionCamera()
        {
            Vector3 anchor=observer.position+Vector3.up*1.67f;
            Quaternion rotation=Quaternion.Euler(pitch,(float)view.Yaw*Mathf.Rad2Deg,0);
            Vector3 offset=rotation*new Vector3(.52f,0,-5.35f);
            RaycastHit hit;
            cameraDistance=Physics.SphereCast(anchor,.23f,offset.normalized,out hit,offset.magnitude,
                Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore)
                ? Mathf.Max(.03f,hit.distance-.06f) : offset.magnitude;
            eye.transform.SetPositionAndRotation(anchor+offset.normalized*cameraDistance,rotation);
            // With a pillar against the camera the local avatar would fill the frame.
            observer.gameObject.SetActive(cameraDistance>1.25f);
        }

        Vector3 AimPoint(Transform target)
        {
            return target.position+((target==guard || target==courier || target==clock)?Vector3.up*1.18f:Vector3.zero);
        }

        Transform PickTarget(Ray ray)
        {
            Transform chosen=null;
            float best=24;
            RaycastHit hit;
            if(Physics.Raycast(ray,out hit,best,Physics.DefaultRaycastLayers,QueryTriggerInteraction.Ignore))
                best=hit.distance;
            foreach(Transform candidate in targets)
            {
                if(!candidate.gameObject.activeInHierarchy) continue;
                Vector3 delta=AimPoint(candidate)-ray.origin;
                float along=Vector3.Dot(ray.direction,delta);
                if(along<=0 || along>=best) continue;
                float radius=(candidate==balls[0] || candidate==balls[1])?.30f:.59f;
                Vector3 miss=delta-ray.direction*along;
                if(candidate!=crate && radius>.4f) miss.y*=.63f;
                if(miss.sqrMagnitude>radius*radius) continue;
                chosen=candidate;
                best=along;
            }
            return chosen;
        }

        int CommandFor(Transform target)
        {
            if(target==crate) return 1;
            if(target==courier) return 2;
            if(target==guard) return view.Session.Guard.Shielded?5:6;
            if(target==balls[0]) return 3;
            if(target==balls[1]) return 4;
            if(target==clock) return view.Index==3?4:3;
            return -1;
        }

        void PreviewAction()
        {
            Clearance condition=view.Index==1 ? Inspect() : Clearance.Safe;
            if(previewed==view.Session.Pending && lastProbe==condition) return;
            previewed=view.Session.Pending;
            lastProbe=condition;
            forecast=view.Session.Preview(condition);
            prediction=forecast==null ? "" : forecast.Step==view.Session.Step
                ? "不能执行   /   "+forecast.Notice
                : "下一步   /   "+forecast.Guard.Position+" 号岗     守卫 "+forecast.Guard.Health+
                    "     信使 "+forecast.Courier.Health+"     "+forecast.Notice;
        }

        void Confirm()
        {
            int index=view.Index;
            if(index<0) return;
            if(view.Commit(index==1 ? Inspect() : Clearance.Safe))
            {
                effectiveAction=index;
                castTime=Time.unscaledTime;
            }
            Paint();
        }

        void RestartLab()
        {
            view.Reset();
            pitch=14; stride=0; walking=0; effectiveAction=-1; castTime=-10; focus=null; exportStatus="";
            AnimateWalk(Vector3.zero);
            Paint();
        }

        void SetAim(bool value)
        {
            if(aiming==value) return;
            aiming=value;
            Cursor.lockState=value?CursorLockMode.Locked:CursorLockMode.None;
            Cursor.visible=!value;
        }
        void OnDisable() { SetAim(false); }
        void OnApplicationFocus(bool active) { if(!active) SetAim(false); }

        void Update()
        {
            if(checking) return;
            var mouse=Mouse.current;
            var kb=Keyboard.current;
            SetAim(Application.isFocused && mouse!=null && mouse.rightButton.isPressed && !view.Debug);
            if(aiming) Orbit(mouse.delta.ReadValue());
            Vector3 prior=observer.position;
            if(kb!=null)
            {
                view.Move(kb.dKey.ReadValue()-kb.aKey.ReadValue(),kb.wKey.ReadValue()-kb.sKey.ReadValue(),
                    kb.eKey.ReadValue()-kb.qKey.ReadValue(),Time.unscaledDeltaTime);
                if(kb.rKey.wasPressedThisFrame) { RestartLab(); return; }
                if(kb.tabKey.wasPressedThisFrame) view.Debug=!view.Debug;
            }
            Paint();
            AnimateWalk(observer.position-prior);
            if(view.Session.End) { focus=null; return; }
            Vector2 pointer=mouse==null ? Vector2.zero : mouse.position.ReadValue();
            bool inWorld=aiming || (pointer.y>Screen.height*.29f && pointer.y<Screen.height*.86f);
            focus=!view.Debug && inWorld ? PickTarget(aiming ? eye.ViewportPointToRay(new Vector3(.5f,.5f,0))
                : eye.ScreenPointToRay(pointer)) : null;
            if(kb!=null && kb.escapeKey.wasPressedThisFrame) view.Cancel();
            else if(kb!=null && kb.enterKey.wasPressedThisFrame) Confirm();
            else if(mouse!=null && mouse.leftButton.wasPressedThisFrame && focus) view.Pick(CommandFor(focus));
            else if(kb!=null)
                for(int i=0;i<7;i++) if(kb[Digits[i]].wasPressedThisFrame) view.Pick(i);
            PreviewAction();
        }
    }
}
