using System;
using System.IO;
using System.Drawing;
using System.Drawing.Imaging;
using System.Collections.Generic;
using System.Windows.Forms;

namespace Haida {
    // Build-time fixture only. No external launch or clipboard access in the test build.
    internal static class TestRecord {
        internal static List<string> Calls=new List<string>();
        internal static void Add(string cmd){Calls.Add(cmd);}
        internal static int Render(){
            using (var w=new Launcher()) {
                w.CreateControl();
                using (var image=new Bitmap(w.ClientSize.Width,w.ClientSize.Height)){
                    using(var g=Graphics.FromImage(image)){
                        g.Clear(w.BackColor);
                        typeof(Launcher).GetMethod("OnPaint",System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance)
                          .Invoke(w,new object[]{new PaintEventArgs(g,w.ClientRectangle)});
                        g.ResetTransform();
                        foreach(Control c in w.Controls){
                            if (!w.ClientRectangle.Contains(c.Bounds)) return 73;
                            using (var sub=new Bitmap(c.Width,c.Height)){
                                c.DrawToBitmap(sub,c.ClientRectangle);
                                g.DrawImageUnscaled(sub,c.Left,c.Top);
                            }
                        }
                    }
                    image.Save(Path.Combine(App.Root,"launcher.png"),ImageFormat.Png);
                }
                if(w.Controls.Count!=4 || Calls.Count!=0)return 70;
                w.Dispatch("--open");w.Dispatch("--demo");w.Dispatch("--guide");w.Dispatch("copy");
                var expected="--new-tab \""+App.Portal+"\"";
                if(Calls.Count!=4 || Calls[0]!=expected || !Calls[1].Contains(".html\"") ||
                    !Calls[2].Contains(".pdf\"") || Calls[3]!="copy script")return 71;
                File.WriteAllLines(Path.Combine(App.Root,"targets.txt"),Calls);
            }
            return 0;
        }
    }
}
