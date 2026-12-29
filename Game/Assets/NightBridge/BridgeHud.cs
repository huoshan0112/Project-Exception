using UnityEngine;

namespace NightBridge
{
    public sealed partial class NightBridgeLab
    {
        static readonly Color Slate=new Color(.026f,.065f,.105f,.93f);
        static readonly Color Mint=new Color(.50f,.95f,.86f);
        static readonly Color Amber=new Color(1,.77f,.45f);
        static readonly Color Paper=new Color(.91f,.95f,.98f);
        static readonly Color Quiet=new Color(.64f,.74f,.80f);
        GUIStyle labelStyle,clickStyle;

        void Fill(Rect r,Color ink)
        {
            var old=GUI.color;
            GUI.color=ink;
            GUI.DrawTexture(r,Texture2D.whiteTexture);
            GUI.color=old;
        }

        void TextAt(Rect r,string value,int size,Color tint,bool center=false)
        {
            labelStyle.alignment=center?TextAnchor.MiddleCenter:TextAnchor.MiddleLeft;
            labelStyle.fontSize=size;
            labelStyle.normal.textColor=tint;
            GUI.Label(r,value,labelStyle);
        }

        bool Press(Rect r,string value,Color ink,bool chosen=false)
        {
            bool hot=r.Contains(Event.current.mousePosition) && !aiming;
            Fill(r,chosen?ink:hot?new Color(.19f,.30f,.37f,.99f):Slate);
            Fill(new Rect(r.x,r.y,r.width,2),ink);
            TextAt(r,value,16,chosen?Slate:ink,true);
            return !aiming && GUI.Button(r,GUIContent.none,clickStyle);
        }

        string TargetTitle(Transform t)
        {
            if(t==guard) return "守卫   /   拒绝";
            if(t==courier) return "信使   /   交换生命";
            if(t==clock) return "计时员   /   延期";
            if(t==crate) return "货箱   /   换位";
            return t==balls[0]?"红球   /   延期":"蓝球   /   延期";
        }

        void OnGUI()
        {
            if(!eye || !guard || checking) return;
            if(labelStyle==null)
            {
                labelStyle=new GUIStyle{font=font,clipping=TextClipping.Clip};
                clickStyle=new GUIStyle();
            }
            var previous=GUI.matrix;
            GUI.matrix=Matrix4x4.Scale(new Vector3(Screen.width/1100f,Screen.height/680f,1));
            var s=view.Session;
            Fill(new Rect(20,18,508,74),Slate);
            Fill(new Rect(20,18,4,74),Mint);
            TextAt(new Rect(38,23,125,32),"南洄  /  夜桥",19,Mint);
            TextAt(new Rect(165,23,355,32),"交班前保住两人，守卫回到三号岗",16,Paper);
            TextAt(new Rect(38,55,475,27),view.Status,15,Quiet);
            Fill(new Rect(730,18,350,74),Slate);
            int line=0;
            foreach(var t in s.Balls)
            {
                TextAt(new Rect(749,24+line*31,327,31),s.Describe(t),16,line==0?new Color(1,.59f,.51f):new Color(.49f,.81f,1));
                line++;
            }
            if(aiming)
            {
                Fill(new Rect(541,339,18,2),Paper);
                Fill(new Rect(549,331,2,18),Paper);
            }
            if(focus && !view.Debug && !s.End)
            {
                Fill(new Rect(447,108,206,34),Slate);
                TextAt(new Rect(447,108,206,34),TargetTitle(focus),16,Amber,true);
            }
            if(view.Debug)
            {
                Fill(new Rect(20,108,950,268),Slate);
                TextAt(new Rect(35,115,920,211),view.Details,15,Paper);
                if(Press(new Rect(35,328,130,34),"保存回放",Mint)) ExportReplay();
                TextAt(new Rect(182,328,725,34),exportStatus,16,Quiet);
            }
            Fill(new Rect(20,510,1060,66),Slate);
            TextAt(new Rect(36,515,80,53),s.Step.ToString("00")+"/10",23,Mint);
            for(int i=0;i<10;i++)
                Fill(new Rect(20+106*i,505,103,4),i<s.Step?Mint:Quiet);
            TextAt(new Rect(129,515,930,28),view.Prompt,18,Amber);
            TextAt(new Rect(129,543,930,26),forecast==null?view.Hint:prediction,15,Paper);
            for(int i=0;i<7;i++)
                if(Press(new Rect(20+i*112,584,107,40),(i+1)+"  "+BridgeView.Labels[i],Paper,view.Index==i)) view.Pick(i);
            if(Press(new Rect(807,584,87,40),"确认",Mint)) Confirm();
            if(Press(new Rect(900,584,87,40),"取消",Quiet)) view.Cancel();
            if(Press(new Rect(993,584,87,40),"重开",Amber)) RestartLab();
            Fill(new Rect(20,631,1060,32),Slate);
            TextAt(new Rect(30,631,1040,32),"WASD  移动      右键  转向      左键  选取      Enter  确认      Esc  取消      Tab  记录      R  重开",14,Quiet,true);
            GUI.matrix=previous;
        }
    }
}
