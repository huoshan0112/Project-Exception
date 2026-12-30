using System.Linq;
using ProjectException;
using UnityEditor;
using UnityEngine;

// The window renders only actions, public announcements and the player's evidence.
// An isolated session lets authors experiment without mutating the open scene.
public sealed class LastTrainWindow : EditorWindow
{
    [System.NonSerialized] GameSession session;
    [System.NonSerialized] string bookmark;
    static readonly Color Ink=new Color32(18,33,46,255), Panel=new Color32(32,53,68,255);
    static readonly Color Accent=new Color32(255,194,101,255), Mint=new Color32(115,225,194,255);
    static readonly Color Paper=new Color32(237,244,246,255), Muted=new Color32(165,188,198,255);

    [MenuItem("Project Exception/南洄七人/末班车 · 互动推演")]
    static void ShowTrain()
    {
        var window=GetWindow<LastTrainWindow>("末班车");
        window.minSize=new Vector2(820,680);
        window.Show();
    }
    void Restart()
    {
        var text=Resources.Load<TextAsset>("NanHuiV1");
        if(text==null) throw new System.InvalidOperationException("Missing NanHuiV1");
        session=GameSession.LastTrain(text.text);
        bookmark=null;
    }
    void Draw(float x,float y,float w,float h,string line,int size,Color color)
    {
        var style=new GUIStyle(EditorStyles.label) {fontSize=size,wordWrap=true,alignment=TextAnchor.MiddleLeft};
        style.normal.textColor=color;
        GUI.Label(new Rect(x,y,w,h),line,style);
    }
    void Box(float x,float y,float w,string name,string detail,bool active,bool here)
    {
        EditorGUI.DrawRect(new Rect(x,y,w,65),Panel);
        EditorGUI.DrawRect(new Rect(x,y,4,65),active?Accent:Muted);
        Draw(x+13,y+5,w-20,25,name+(here?"   ·   你在此":""),15,here?Mint:Paper);
        Draw(x+13,y+29,w-20,29,detail,13,active?Accent:Muted);
    }
    static void Changed() { GUIUtility.ExitGUI(); }
    void OnGUI()
    {
        if(session==null) Restart();
        var f=session.Train;
        int t=session.Minute;
        bool end=t>=TrainField.End;
        float width=position.width, left=width*0.57f;
        EditorGUI.DrawRect(new Rect(0,0,width,position.height),Ink);
        Draw(24,12,330,36,"末班车   /   江湾中央车站",21,Paper);
        Draw(24,47,410,25,"七月十七日     非致命异场     F0  ·  分钟推演",12,Muted);
        Draw(width-330,14,312,42,end?"本站已结算":"距发车  "+(18-t)+"  分钟    /    广播  "+f.Platform+"站台",17,Accent);
        EditorGUI.DrawRect(new Rect(24,82,width-48,3),Panel);
        EditorGUI.DrawRect(new Rect(24,82,(width-48)*t/18f,3),Mint);
        Draw(24,96,left-44,50,"让工程线重新通车，或替另一条线争取发车。末班车只认最后广播指向的站台，每台只接受第一份登记。",14,Paper);
        bool atStation=t>0 && !end;
        float half=(left-52)/2;
        Box(24,160,left-42,"广播厅",t<f.ChannelFreeAt?"频道占用至第 "+f.ChannelFreeAt+" 分钟":"大厅每人可改播一次",false,f.Position==TrainRoom.Hall);
        EditorGUI.DrawRect(new Rect(24+half/2,225,2,22),Muted);
        EditorGUI.DrawRect(new Rect(left-19-half/2,225,2,22),Muted);
        Box(24,247,half,"东站台",f.EastClaim,f.Platform=="东",f.Position==TrainRoom.East);
        Box(34+half,247,half,"西站台",f.WestClaim,f.Platform=="西",f.Position==TrainRoom.West);
        Draw(24,320,left-42,51,f.Streetscape+"  ·  往返渡口单程 "+session.CrossingMinutes+" 分钟",14,f.TunnelOpen?Mint:Accent);
        Draw(24,372,left-42,25,(f.HasTicket?"已持票":"无票")+"    /    "+(f.HasTape?(f.TapeSpent?"磁带已用":"磁带可用"):"未持有磁带"),13,Mint);
        Draw(24,399,left-42,53,f.Evidence,13,Paper);
        Draw(24,455,left-42,42,"在站台用磁带改播一次，连续占频两分钟。可替别人争取发车。提前离场后不能重入。",12,Muted);
        Draw(left+6,96,width-left-30,42,"车站动态    /    最新在上",15,Mint);
        int y=145;
        foreach(var line in f.News.Reverse().Take(9))
        {
            Draw(left+6,y,width-left-30,37,line,12,line.Contains("你")?Accent:Paper);
            y+=38;
        }
        if(t==0)
        {
            if(GUI.Button(new Rect(24,516,202,35),"前往站外  ·  3 分钟"))
            {
                if(session.Submit(1,session.Revision,SessionAction.TravelToDistrict)) session.Advance(3);
                Changed();
            }
        }
        if(atStation)
        {
            int i=0;
            foreach(var action in session.TrainOptions())
            {
                float step=(width-48)/4;
                if(GUI.Button(new Rect(24+(i%4)*step,510+i/4*38,step-5,34),TrainField.Label(action)))
                {
                    if(session.Submit(100+t,session.Revision,SessionAction.Field,action.ToString())) session.Advance(t+1);
                    Changed();
                }
                i++;
            }
            if(f.PlayerWithdrew) Draw(24,513,left,38,"你已撤出。可等待车站发布定局公告。",14,Paper);
        }
        if(end)
        {
            Draw(24,502,width-48,38,t==18?"选一条路实走至"+(session.AtFerry?"街区":"渡口")+"。车站定局不授予白塔执行权。":
                "第 "+t+" 分钟 · 已到"+(session.AtFerry?"渡口":"街区")+"。",15,Paper);
            int i=0;
            float widthPerRoad=(width-48)/5;
            foreach(var road in f.Roads)
            {
                var rect=new Rect(24+widthPerRoad*i++,546,widthPerRoad-6,41);
                if(!road.Open || t!=18)
                {
                    EditorGUI.DrawRect(rect,Panel);
                    Draw(rect.x+6,rect.y,rect.width-10,rect.height,road.Name+(road.Open?" · "+road.Minutes+" 分":" · 封闭"),13,road.Open?Mint:Muted);
                }
                else if(GUI.Button(rect,road.Name+" · "+road.Minutes+" 分"))
                {
                    var action=session.AtFerry?SessionAction.TravelToDistrict:SessionAction.TravelToFerry;
                    if(session.Submit(900,session.Revision,action,road.Key)) session.Advance(t+road.Minutes);
                    Changed();
                }
            }
        }
        if(!end && GUI.Button(new Rect(24,613,150,34),t==0?"不介入，查看结局":"快进至发车")) { session.Advance(18); Changed(); }
        if(atStation && GUI.Button(new Rect(182,613,110,34),"等待 1 分钟")) { session.Advance(t+1); Changed(); }
        if(GUI.Button(new Rect(width-410,613,110,34),"临时存档")) bookmark=session.Save();
        if(bookmark!=null && GUI.Button(new Rect(width-292,613,110,34),"恢复存档")) { session=GameSession.Load(bookmark); Changed(); }
        if(GUI.Button(new Rect(width-174,613,150,34),"重新开始")) { Restart(); Changed(); }
    }
}
