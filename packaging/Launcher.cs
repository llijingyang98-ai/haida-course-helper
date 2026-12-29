using System;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Windows.Forms;

[assembly: AssemblyTitle("海大选课助手")]
[assembly: AssemblyDescription("海大选课助手 Windows 启动器 · 个人工具")]
[assembly: AssemblyProduct("海大选课助手")]
[assembly: AssemblyVersion("2.5.1.0")]
[assembly: AssemblyFileVersion("2.5.1.0")]

namespace Haida {
    internal static class App {
        internal const string Portal = "https://jxgl.hainanu.edu.cn/jsxsd/framework/xsMainV.htmlx";
        internal const string Guide = "图文教程.pdf";
        internal const string Demo = "离线演练.html";
        internal const string Script = @"油猴脚本\haida.user.js";
        internal static readonly string Root = AppDomain.CurrentDomain.BaseDirectory;
        internal static string EdgePath() {
            foreach (var folder in new[]{Environment.SpecialFolder.ProgramFilesX86, Environment.SpecialFolder.ProgramFiles,
                                         Environment.SpecialFolder.LocalApplicationData}) {
                string path = Environment.GetFolderPath(folder);
                if (String.IsNullOrEmpty(path)) continue;
                string app = Path.Combine(path, @"Microsoft\Edge\Application\msedge.exe");
                if (File.Exists(app)) return app;
            }
            return null;
        }
        internal static byte[] Bytes() {
            using (var data = Assembly.GetExecutingAssembly().GetManifestResourceStream("haida.user.js"))
            using (var buf = new MemoryStream()) {
                if (data == null) throw new InvalidDataException("没有找到内嵌脚本。请重新解压完整文件。");
                data.CopyTo(buf);
                return buf.ToArray();
            }
        }
        internal static string Digest(byte[] data) {
            using (var sha = SHA256.Create()) return BitConverter.ToString(sha.ComputeHash(data)).Replace("-","").ToLowerInvariant();
        }
        internal static string Local(string name) {
            if (name != Demo && name != Guide) throw new ArgumentException();
            string path = Path.Combine(Root, name);
            if (!File.Exists(path)) throw new FileNotFoundException("未找到「"+name+"」。请先完整解压 ZIP，再从解压后的文件夹打开。");
            return path;
        }
        internal static ProcessStartInfo Target(string action) {
            string edge = EdgePath();
            if (edge == null) throw new FileNotFoundException("未找到 Microsoft Edge。请在安装了油猴的浏览器里打开海大教务页。");
            var address = action == "--open" ? Portal :
                action == "--demo" ? new Uri(Local(Demo)).AbsoluteUri :
                action == "--guide" ? new Uri(Local(Guide)).AbsoluteUri : null;
            if (address == null) throw new ArgumentException("无效的启动选项。");
            return new ProcessStartInfo(edge, "--new-tab \""+address+"\"") {
                UseShellExecute = false, WorkingDirectory = Path.GetDirectoryName(edge)
            };
        }
        internal static void Open(string action) {
            var info = Target(action);
#if KIT_TEST
            TestRecord.Add(info.Arguments);
            File.WriteAllText(Path.Combine(Root,"open-target.txt"),info.Arguments);
#else
            using (var process = Process.Start(info)) {
                if (process == null) throw new InvalidOperationException("未能启动 Edge，请手动打开教务页。");
            }
#endif
        }
        internal static int Check() {
            if (!File.Exists(Path.Combine(Root,Script)) || Digest(Bytes()) != Digest(File.ReadAllBytes(Path.Combine(Root,Script)))) return 11;
            if (!File.Exists(Path.Combine(Root,"使用说明.txt")) || !File.Exists(Path.Combine(Root,"一键运行.bat"))) return 12;
            if (!File.Exists(Path.Combine(Root,Demo)) || !File.Exists(Path.Combine(Root,Guide))) return 13;
            if (EdgePath()==null) return 14;
            if (!Target("--open").Arguments.Contains(Portal)) return 15;
            if (!Target("--demo").Arguments.Contains("file:///") || !Target("--guide").Arguments.Contains("file:///")) return 16;
            return 0;
        }
        [STAThread]
        static int Main(string[] args) {
            try {
                if (args.Length==1 && args[0]=="--check") return Check();
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
#if KIT_TEST
                if (args.Length==1 && args[0]=="--render") return TestRecord.Render();
#endif
                if (args.Length==1) {
                    if (args[0]!="--open" && args[0]!="--guide" && args[0]!="--demo") return 20;
                    Open(args[0]);
                } else if (args.Length==0) {
                    using (var win = new Launcher()) Application.Run(win);
                } else return 20;
                return 0;
            } catch (Exception ex) {
                if (args.Length==0 || args[0]!="--check")
                    MessageBox.Show(ex.Message,"海大选课助手", MessageBoxButtons.OK,MessageBoxIcon.Warning);
                return 10;
            }
        }
    }

    internal static class Ink {
        internal static readonly Color Teal=Color.FromArgb(0,105,99), Navy=Color.FromArgb(17,50,62),
            Pale=Color.FromArgb(232,246,241), Grey=Color.FromArgb(73,99,109), Paper=Color.FromArgb(248,250,249);
        internal static GraphicsPath Round(RectangleF r, float radius) {
            var p=new GraphicsPath();
            float d=radius*2;
            p.AddArc(r.X,r.Y,d,d,180,90);p.AddArc(r.Right-d,r.Y,d,d,270,90);
            p.AddArc(r.Right-d,r.Bottom-d,d,d,0,90);p.AddArc(r.X,r.Bottom-d,d,d,90,90);
            p.CloseFigure();return p;
        }
        internal static void Label(Graphics g,string s,float x,float y,float size,Color col,bool bold) {
            using(var f=new Font("Microsoft YaHei UI",size,bold?FontStyle.Bold:FontStyle.Regular,GraphicsUnit.Pixel))
            using(var b=new SolidBrush(col))
                g.DrawString(s,f,b,x,y,StringFormat.GenericTypographic);
        }
        internal static void Calendar(Graphics g, float x, float y, float k) {
            var state=g.Save();
            g.TranslateTransform(x,y); g.ScaleTransform(k,k);
            using(var box=Round(new RectangleF(0,7,52,44),9))
            using(var fill=new SolidBrush(Color.FromArgb(211,246,231)))
            using(var pen=new Pen(Teal,4))
            using(var light=new Pen(Color.FromArgb(143,226,193),5)) {
                g.FillPath(fill,box);
                pen.StartCap=pen.EndCap=LineCap.Round;
                pen.LineJoin=LineJoin.Round;
                light.StartCap=light.EndCap=LineCap.Round;
                g.DrawLine(light,13,2,13,12);g.DrawLine(light,39,2,39,12);
                g.DrawLine(pen,9,19,43,19);
                g.DrawLines(pen,new[]{new Point(16,34),new Point(23,40),new Point(36,27)});
            }
            g.Restore(state);
        }
    }
    internal class ActionButton : Button {
        internal float Zoom;
        internal bool Primary;
        internal string Hint;
        internal int Position;
        bool over;
        public ActionButton() {
            FlatStyle=FlatStyle.Flat;FlatAppearance.BorderSize=0;
            Cursor=Cursors.Hand;UseVisualStyleBackColor=false;
            SetStyle(ControlStyles.UserPaint|ControlStyles.AllPaintingInWmPaint|ControlStyles.OptimizedDoubleBuffer,true);
        }
        protected override void OnMouseEnter(EventArgs e){base.OnMouseEnter(e);over=true;Invalidate();}
        protected override void OnMouseLeave(EventArgs e){base.OnMouseLeave(e);over=false;Invalidate();}
        protected override void OnPaint(PaintEventArgs e) {
            Graphics g=e.Graphics; g.Clear(Ink.Paper);
            g.SmoothingMode=SmoothingMode.AntiAlias;g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
            g.ScaleTransform(Zoom,Zoom);
            float w=Width/Zoom,h=Height/Zoom;
            var bg=Primary?(over?Color.FromArgb(0,85,82):Ink.Teal):(over?Ink.Pale:Color.White);
            var fg=Primary?Color.White:Ink.Navy;
            using(var box=Ink.Round(new RectangleF(1,1,w-2,h-2),12))
            using(var brush=new SolidBrush(bg))
            using(var line=new Pen(Primary?bg:(over?Ink.Teal:Color.FromArgb(206,221,218)),1.3f)){
                g.FillPath(brush,box);g.DrawPath(line,box);
            }
            if(Primary) {
                Ink.Label(g,Text,24,15,21,fg,true);
                Ink.Label(g,Hint,24,48,14,Color.FromArgb(216,246,236),false);
                using(var arrow=new Pen(fg,2.6f)){
                    arrow.EndCap=arrow.StartCap=LineCap.Round;
                    g.DrawLine(arrow,w-58,43,w-30,43);
                    g.DrawLines(arrow,new[]{new PointF(w-40,33),new PointF(w-30,43),new PointF(w-40,53)});
                }
            } else {
                Ink.Label(g,"0"+Position,16,12,13,Ink.Teal,true);
                Ink.Label(g,Text,16,34,17,fg,true);
                Ink.Label(g,Hint,16,63,13,Ink.Grey,false);
            }
            if(Focused&&ShowFocusCues){
                using(var border=new Pen(Primary?Color.White:Ink.Teal,1.4f))
                using(var p=Ink.Round(new RectangleF(5,5,w-10,h-10),9)) {
                    border.DashStyle=DashStyle.Dash;g.DrawPath(border,p);
                }
            }
        }
    }
    internal class Launcher : Form {
        internal float Z;
        string message="启动器只打开页面。选课前，请先用「只查一轮」核对班级。";
        bool warning;
        internal Launcher() {
            AutoScaleMode=AutoScaleMode.None;
            Text="海大选课助手  ·  2.5.1"; StartPosition=FormStartPosition.CenterScreen;
            Icon=Icon.ExtractAssociatedIcon(Application.ExecutablePath);
            FormBorderStyle=FormBorderStyle.FixedSingle;
            MaximizeBox=false;DoubleBuffered=true;BackColor=Ink.Paper;
            using(var g=CreateGraphics()) Z=g.DpiX/96f;
            Rectangle area=Screen.FromControl(this).WorkingArea;
            Z=Math.Min(Z,Math.Min((area.Height-66)/440f,(area.Width-28)/692f));
            Z=Math.Max(.68f,Z);
            ClientSize=new Size(Px(692),Px(440));
            Add("打开海大教务","使用 Microsoft Edge，登录后可在入口提前填课",0,30,146,632,86,"--open");
            Add("离线演练","用虚构课程练习",1,30,248,202,98,"--demo");
            Add("图文教程","从添加到核对结果",2,245,248,202,98,"--guide");
            Add("复制油猴脚本","仅安装或更新时使用",3,460,248,202,98,"copy");
            KeyPreview=true;
            KeyDown+=(s,e)=>{ if(e.KeyCode==Keys.Escape)Close(); };
        }
        int Px(float n){return (int)Math.Round(n*Z);}
        void Add(string name,string hint,int index,int x,int y,int width,int height,string action){
            var b=new ActionButton{Text=name,AccessibleName=name,AccessibleDescription=hint,
                TabIndex=index,Zoom=Z,Primary=index==0,Hint=hint,Position=index,
                Bounds=new Rectangle(Px(x),Px(y),Px(width),Px(height)),BackColor=Ink.Paper};
            b.Click+=(s,e)=>Dispatch(action);Controls.Add(b);
        }
        internal void Dispatch(string action) {
            try{
                warning=false;
                if(action=="copy"){
                    string script=Encoding.UTF8.GetString(App.Bytes()).TrimStart('\uFEFF');
#if KIT_TEST
                    TestRecord.Add(script.StartsWith("// ==UserScript==")?"copy script":"invalid script");
#else
                    Clipboard.SetText(script,TextDataFormat.UnicodeText);
#endif
                    message="已复制脚本。在油猴编辑器中全选、粘贴，再按 Ctrl + S 保存。";
                }else{
                    App.Open(action);
                    message=action=="--open"?"已请求打开教务页。请在浏览器内登录并选择当前批次。":
                        action=="--demo"?"已打开本地演练。示例课程不会影响教务系统。":"已请求打开图文教程。也可以双击文件夹内的 PDF。";
                }
            }catch(Exception ex){
                warning=true;message="操作未完成。请查看「使用说明.txt」中的排查步骤。";
                MessageBox.Show(this,ex.Message,Text,MessageBoxButtons.OK,MessageBoxIcon.Warning);
            }
            Invalidate();
        }
        protected override void OnPaint(PaintEventArgs e) {
            base.OnPaint(e);Graphics g=e.Graphics;g.ScaleTransform(Z,Z);
            g.SmoothingMode=SmoothingMode.AntiAlias;g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
            using(var b=new SolidBrush(Ink.Navy))g.FillRectangle(b,0,0,692,121);
            Ink.Calendar(g,34,34,1);
            Ink.Label(g,"海大选课助手",109,25,29,Color.White,true);
            Ink.Label(g,"Windows 版    /    个人工具    /    2.5.1",110,70,14,Color.FromArgb(179,218,210),false);
            using(var p=new Pen(Color.FromArgb(72,127,131),2)){
                for(int n=0;n<5;n++){
                    using(var r=Ink.Round(new RectangleF(489+n*32,39,23,42),6)){
                        if(n==1||n==4)using(var f=new SolidBrush(n==1?Color.FromArgb(121,217,185):Color.FromArgb(249,190,96)))g.FillPath(f,r);
                        else g.DrawPath(p,r);
                    }
                }
            }
            using(var r=Ink.Round(new RectangleF(30,366,632,47),10))
            using(var b=new SolidBrush(warning?Color.FromArgb(255,238,222):Ink.Pale))g.FillPath(b,r);
            Ink.Label(g,message,47,379,14,warning?Color.FromArgb(151,61,26):Ink.Teal,false);
        }
    }
}
