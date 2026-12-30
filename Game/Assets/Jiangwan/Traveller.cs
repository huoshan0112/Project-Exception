using UnityEngine;
using System.Collections.Generic;
using ProjectException;

namespace Jiangwan
{
    internal sealed class Traveller
    {
        public readonly Transform body;
        readonly Transform[] limbs=new Transform[4];
        public string key, name;
        public Vector2 pos, goal;
        public TrainRoom room;
        float phase;
        readonly Queue<Vector2> turns=new Queue<Vector2>();
        public static Vector3 At(Vector2 p,float h=0)=>new Vector3(p.x,h,p.y);
        public static Vector2 Door(TrainRoom room)=>room==TrainRoom.Street?new Vector2(0,-2.12f):
            new Vector2(room==TrainRoom.West?-5:5,.56f);
        public Traveller(Yard y,Transform parent,string id,string title,Vector2 origin,int coat,int style)
        {
            pos=goal=origin;
            key=id; name=title;
            body=new GameObject(title).transform;
            body.SetParent(parent,false);
            body.position=At(origin);
            body.rotation=Quaternion.Euler(0,175,0);
            int skin=style%3==0?0xd89872:0xe7b68e;
            int hair=style%3==1?0x523028:style%4==3?0x76767a:0x18202b;
            int scarf=id=="player"?Yard.Gold:style%2==1?0xdebd9c:0x293648;
            y.Box(0,.93f,0,.43f,.54f,.28f,coat);
            y.Box(0,.72f,-.01f,.46f,style%2==0?.27f:.54f,.32f,coat);
            y.Box(0,1.21f,0,.22f,.18f,.2f,skin);
            y.Box(0,1.18f,0,.43f,.11f,.34f,scarf);
            y.Box(-.09f,1.03f,.16f,.1f,.27f,.045f,scarf,7);
            y.Round(0,1.445f,0,.38f,.455f,.39f,skin);
            y.Round(0,1.55f,-.04f,.425f,.35f,.43f,hair);
            y.Box(.01f,1.592f,.125f,.34f,.11f,.14f,hair,style%2==0?12:-10);
            y.Box(0,1.416f,.193f,.049f,.057f,.048f,skin);
            for(int s=-1;s<=1;s+=2)
            {
                y.Box(.078f*s,1.458f,.178f,.038f,.034f,.024f,Yard.Black);
                y.Round(.171f*s,1.427f,-.08f,.069f,.21f,.17f,hair);
            }
            if(style%3==1) y.Round(0,1.29f,-.165f,.39f,.59f,.26f,hair);
            if(style%3==2) y.Box(0,1.655f,.07f,.48f,.077f,.51f,coat);
            if(style%2==0)
            {
                y.Box(0,.965f,-.21f,.35f,.45f,.2f,0x503d36);
                y.Box(0,.945f,-.316f,.27f,.065f,.035f,scarf);
            }
            y.Finish("衣领",body);
            for(int i=0;i<4;i++)
            {
                int s=i%2==0?-1:1;
                if(i<2)
                {
                    y.Box(0,-.28f,0,.157f,.56f,.2f,0x242e3d);
                    y.Box(0,-.584f,.05f,.18f,.145f,.29f,Yard.Black);
                }
                else
                {
                    y.Box(0,-.177f,0,.14f,.43f,.224f,coat,s*5);
                    y.Round(.035f*s,-.45f,.012f,.116f,.176f,.15f,skin);
                }
                var pivot=y.Finish(i<2?"步":"袖",body);
                pivot.localPosition=i<2?new Vector3(s*.109f,.66f,0):new Vector3(s*.257f,1.12f,0);
                limbs[i]=pivot;
            }
            body.localScale=Vector3.one*(.93f+style%4*.043f);
            y.Round(0,.023f,0,.96f,.013f,.49f,0x12232b);
            if(id=="player") for(int i=0;i<28;i++){
                float a=i*Mathf.PI/14;
                y.Box(.48f*Mathf.Cos(a),.034f,.48f*Mathf.Sin(a),.084f,.015f,.082f,Yard.Gold);
            }
            shadow=y.Finish("地影",parent);
        }
        readonly Transform shadow;
        public void Warp(Vector2 target)
        {
            turns.Clear(); goal=pos=target;
            body.position=At(pos); shadow.position=At(pos);
        }
        public void To(Vector2 target)
        {
            if(goal==target) return;
            goal=target;
            turns.Clear();
            // All four convex areas meet at the hall. Replan from actual feet.
            var start=Zone(pos);
            var end=Zone(goal);
            if(start!=end)
            {
                if(start!=TrainRoom.Hall) turns.Enqueue(Door(start));
                if(end!=TrainRoom.Hall) turns.Enqueue(Door(end));
            }
            turns.Enqueue(goal);
        }
        public static TrainRoom Zone(Vector2 p)=>p.y< -2.12f?TrainRoom.Street:
            p.x< -5?TrainRoom.West:p.x>5?TrainRoom.East:TrainRoom.Hall;
        public bool Walk(float dt,float pace)
        {
            bool moving=turns.Count>0;
            if(moving)
            {
                var next=turns.Peek();
                var delta=next-pos;
                if(delta.sqrMagnitude>.0001f)
                    body.rotation=Quaternion.Slerp(body.rotation,Quaternion.LookRotation(At(delta)),dt*14);
                pos=Vector2.MoveTowards(pos,next,dt*pace);
                phase+=dt*pace*3.3f;
                if(pos==next) turns.Dequeue();
            }
            float swing=moving?Mathf.Sin(phase)*29:0;
            for(int i=0;i<4;i++)
                limbs[i].localRotation=Quaternion.Euler((i==1||i==2)?swing:-swing,0,0);
            body.position=At(pos,moving?Mathf.Abs(swing)*.0016f:0);
            shadow.position=At(pos);
            return turns.Count==0;
        }
    }
}
