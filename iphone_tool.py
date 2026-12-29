import os, sys, subprocess, threading, time, shutil, json
NO_WINDOW = 0x08000000
import tkinter as tk
from tkinter import messagebox
# UPDATE STEP 1 START
import hashlib, urllib.request
from datetime import datetime
CUR_USER = ""
CUR_CREDITS = 0
IS_ADMIN = False
LOGIN_OK = False
def pwd_hash(p):
    return hashlib.sha256(p.encode()).hexdigest()
def users_file():
    return os.path.join(BASE, "users.json")
def load_users():
    try:
        with open(users_file()) as f:
            return json.load(f)
    except:
        return {}
def save_users(d):
    with open(users_file(), "w") as f:
        json.dump(d, f, indent=2)
def get_ip():
    try:
        with urllib.request.urlopen("https://api.ipify.org", timeout=3) as r:
            return r.read().decode().strip()
    except:
        return "Unknown"
def show_login():
    global CUR_USER, CUR_CREDITS, IS_ADMIN, LOGIN_OK
    lr = tk.Tk()
    lr.title("MaaizFixTool Login")
    lr.geometry("420x420")
    lr.configure(bg="#0f2a5c")
    tk.Label(lr, text="Repair Lab Service Centre", bg="#0f2a5c", fg="white", font=("Segoe UI", 15, "bold")).pack(pady=18)
    tk.Label(lr, text="0740661426", bg="#0f2a5c", fg="#ffeb3b", font=("Segoe UI", 12, "bold")).pack(pady=4)
    tk.Label(lr, text="Username", bg="#0f2a5c", fg="white").pack(pady=4)
    eu = tk.Entry(lr, width=35)
    eu.pack(pady=4)
    tk.Label(lr, text="Password", bg="#0f2a5c", fg="white").pack(pady=4)
    ep = tk.Entry(lr, width=35, show="*")
    ep.pack(pady=4)
    rem = tk.BooleanVar()
    try:
        saved = open(os.path.join(BASE, "remember.txt")).read().strip()
        if saved:
            parts = saved.replace(",", "|").split("|")
            eu.insert(0, parts[0])
            if len(parts) == 2:
                ep.insert(0, parts[1])
            rem.set(True)
    except:
        pass
    tk.Checkbutton(lr, text="Remember Me", variable=rem, bg="#0f2a5c", fg="white", selectcolor="#0f2a5c").pack(pady=2)

    def do_login():
        global CUR_USER, CUR_CREDITS, IS_ADMIN, LOGIN_OK
        u = eu.get().strip()
        p = ep.get()
        if not u or not p:
            messagebox.showwarning("Login", "Username and password podunga")
            return
        users = load_users()
        ip = get_ip()
        if u == "admin" and p == "maaiz123":
            CUR_USER = u
            CUR_CREDITS = 999
            IS_ADMIN = True
            LOGIN_OK = True
            users[u] = {"pass": pwd_hash(p), "phone": "0740661426", "credits": 999, "ip": ip, "last": str(datetime.now())}
            save_users(users)
            if rem.get():
                open(os.path.join(BASE, "remember.txt"), "w").write(u + "|" + p)
            else:
                try:
                    os.remove(os.path.join(BASE, "remember.txt"))
                except:
                    pass
            lr.destroy()
            return
        if u not in users:
            messagebox.showerror("Login", "User illa, first Sign Up pannunga")
            return
        if users[u].get("pass") != pwd_hash(p):
            messagebox.showerror("Login", "Password wrong")
            return
        CUR_USER = u
        if int(users[u].get("credits", 0)) < 1:
            messagebox.showwarning("No Credits","Add credit to the username: "+u+"\nMinimum 1 credit is required to login.\nPlease contact admin to add credit.")
            return
        CUR_CREDITS = int(users[u].get("credits", 0))
        IS_ADMIN = False
        LOGIN_OK = True
        users[u]["ip"] = ip
        users[u]["last"] = str(datetime.now())
        save_users(users)
        if rem.get():
            open(os.path.join(BASE, "remember.txt"), "w").write(u + "|" + p)
        else:
            try:
                os.remove(os.path.join(BASE, "remember.txt"))
            except:
                pass
        lr.destroy() 
        
    def open_signup():
        s = tk.Toplevel(lr)
        s.title("Sign Up")
        s.geometry("420x340")
        tk.Label(s, text="Username").pack(pady=6)
        su = tk.Entry(s, width=35)
        su.pack(pady=4)
        tk.Label(s, text="Password").pack(pady=6)
        sp = tk.Entry(s, width=35, show="*")
        sp.pack(pady=4)
        tk.Label(s, text="Phone Number").pack(pady=6)
        sh = tk.Entry(s, width=35)
        sh.pack(pady=4)
        def do_signup():
            u = su.get().strip()
            p = sp.get()
            ph = sh.get().strip()
            if not u or not p:
                messagebox.showwarning("Sign Up", "Username and password podunga")
                return
            users = load_users()
            if u in users or u == "admin":
                messagebox.showerror("Sign Up", "Indha username iruku")
                return
            users[u] = {"pass": pwd_hash(p), "phone": ph, "credits": 0, "ip": "", "last": ""}
            save_users(users)
            messagebox.showinfo("Sign Up", "Done, ipo Login pannunga")
            s.destroy()
        tk.Button(s, text="Sign Up", command=do_signup, width=20).pack(pady=14)
    tk.Button(lr, text="Login", command=do_login, width=22).pack(pady=14)
    tk.Button(lr, text="Sign Up", command=open_signup, width=22).pack(pady=4)
    tk.Label(lr, text="Login panna IP log aagum, admin mattum paakum", bg="#0f2a5c", fg="#cfe3ff", font=("Segoe UI", 9)).pack(pady=14)
    lr.protocol("WM_DELETE_WINDOW", lr.destroy)
    lr.mainloop()
    if not LOGIN_OK:
        sys.exit(0)
# UPDATE STEP 1 END
VERSION = "1.2.0"
UPDATE_URL = "https://raw.githubusercontent.com/maaizfixtool/Maaizfixtool/main/Version.json"
if getattr(sys, "frozen", False):
    BASE = os.path.dirname(sys.executable)
else:
    BASE = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
def logo_path():
    for p in [os.path.join(BASE, "logo.png"), os.path.join(getattr(sys, "_MEIPASS", BASE), "logo.png")]:
        if os.path.exists(p): return p
    return os.path.join(BASE, "logo.png")
def ensure_pmd():
    try:
        from pymobiledevice3.lockdown import create_using_usbmux
        return True
    except Exception:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pymobiledevice3"]); return True
        except Exception: return False
HAS_PMD = ensure_pmd()
CURRENT_DEV = None
current_mode = "NOT CONNECTED"
is_face_id = False
detect_running = False
show_login()
def open_add_credit(): exec("def _f():\n    from tkinter import simpledialog\n    if not IS_ADMIN:\n        messagebox.showwarning('Credit','Admin mattum dhaan credit kuduka mudiyum')\n        return\n    u=simpledialog.askstring('Add Credit','Customer username:')\n    if not u: return\n    c=simpledialog.askstring('Add Credit','Evlo credit kodukanum?')\n    if not c: return\n    try:\n        c=int(c)\n    except:\n        messagebox.showerror('Credit','Number ah podunga'); return\n    users=load_users()\n    if u not in users:\n        messagebox.showerror('Credit','User illa: '+u); return\n    users[u]['credits']=int(users[u].get('credits',0))+c\n    save_users(users)\n    messagebox.showinfo('Credit',u+' ku '+str(c)+' credit add panniyachu. Balance: '+str(users[u]['credits']))\n_f()")
root = tk.Tk(); root.title("MaaizFixTool Version " + VERSION); root.geometry("1180x750"); root.minsize(1180,750); root.configure(bg="#f0f2f5")
top = tk.Frame(root, bg="#1e3a8a", height=100); top.place(x=0,y=0,width=1180,height=100)
logo_x = 15; logo_photo = None
try:
    from PIL import Image, ImageTk
    _logo = Image.open(logo_path()).convert("RGB"); _logo.thumbnail((160,88)); logo_photo = ImageTk.PhotoImage(_logo)
    tk.Label(top, image=logo_photo, bg="#1e3a8a").place(x=12,y=6,width=_logo.width,height=_logo.height); logo_x = 12+_logo.width+12
except Exception:
    tk.Label(top, text="M", font=("Segoe UI",22,"bold"), bg="#1e3a8a", fg="white").place(x=15,y=30); logo_x = 60
tk.Label(top, text="MaaizFixTool", font=("Segoe UI",15,"bold"), bg="#1e3a8a", fg="white").place(x=logo_x,y=18)
tk.Label(top, text="Version " + VERSION, font=("Segoe UI",9,"bold"), bg="#1e3a8a", fg="#ffeb3b").place(x=logo_x+150,y=22)
tk.Label(top, text="Japan Tech Phone Repairing Center", font=("Segoe UI",9), bg="#1e3a8a", fg="#cfe3ff").place(x=logo_x,y=42)
ticker_canvas = tk.Canvas(top, width=340, height=24, bg="#1e3a8a", highlightthickness=0); ticker_canvas.place(x=logo_x,y=64)
ticker_id = ticker_canvas.create_text(340,12,text="MaaizFixTool  -  iPhone / Android Repair Tool", fill="#ff5252", font=("Segoe UI",10,"bold"), anchor="w")
mode_var = tk.StringVar(value="Mode: NOT CONNECTED")
tk.Label(top, textvariable=mode_var, font=("Segoe UI",11,"bold"), bg="#1e3a8a", fg="white").place(x=820,y=12)
tk.Label(top, text="NORMAL  /  RECOVERY  /  DFU", font=("Segoe UI",9), bg="#1e3a8a", fg="#cfe3ff").place(x=820,y=34)
tk.Label(top, text="User: " + CUR_USER + "  |  Credits: " + str(CUR_CREDITS), font=("Segoe UI",10,"bold"), bg="#1e3a8a", fg="#ffeb3b").place(x=820,y=56)
side = tk.Frame(root, bg="#263238", width=110, height=650); side.place(x=0,y=100,width=110,height=650)
tk.Button(side, text="iPhone", font=("Segoe UI",11,"bold"), bg="#37474f", fg="white", relief="flat", command=lambda: show_tab("iphone")).place(x=10,y=20,width=90,height=45)
tk.Button(side, text="Android", font=("Segoe UI",11,"bold"), bg="#37474f", fg="white", relief="flat", command=lambda: show_tab("android")).place(x=10,y=75,width=90,height=45)
tk.Button(side, text="CHECK UPDATE", font=("Segoe UI",9,"bold"), bg="#1565c0", fg="white", relief="flat", command=lambda: check_update(True)).place(x=10,y=130,width=90,height=40)
tk.Button(side, text="ADD CREDIT", font=("Segoe UI",9,"bold"), bg="#ff9800", fg="white", relief="flat", command=lambda: open_add_credit()).place(x=10,y=175,width=90,height=40)
tk.Label(side, text="Version " + VERSION, font=("Segoe UI",9,"bold"), bg="#263238", fg="#90caf9").place(x=10,y=610,width=90,height=20)
main = tk.Frame(root, bg="#f0f2f5"); main.place(x=110,y=100,width=1070,height=650)
iphone_frame = tk.Frame(main, bg="#f0f2f5"); iphone_frame.place(x=0,y=0,width=1070,height=650)
phone_canvas = tk.Canvas(iphone_frame, width=220, height=460, bg="white", bd=2, relief="sunken"); phone_canvas.place(x=10,y=10)
d_name=tk.StringVar(value="-"); d_model=tk.StringVar(value="-"); d_ios=tk.StringVar(value="-"); d_serial=tk.StringVar(value="-"); d_ecid=tk.StringVar(value="-"); d_imei=tk.StringVar(value="-"); d_imei2=tk.StringVar(value="-"); d_iccid=tk.StringVar(value="-"); d_batlife=tk.StringVar(value="-"); d_storage=tk.StringVar(value="-")
status_var = tk.StringVar(value="Status: Not connected. Connect phone and press DETECT DEVICE.")
info_frame = tk.Frame(iphone_frame, bg="white", bd=1, relief="solid"); info_frame.place(x=245,y=10,width=400,height=340)
tk.Label(info_frame, text="Device Information", font=("Segoe UI",12,"bold"), bg="#1565c0", fg="white").place(x=0,y=0,width=400,height=30)
y=42
for label,var in [("Device Name",d_name),("Model",d_model),("iOS Version",d_ios),("Serial Number",d_serial),("ECID",d_ecid),("IMEI",d_imei),("IMEI 2",d_imei2),("ICCID",d_iccid),("Battery Life",d_batlife),("Hard Disk",d_storage)]:
    tk.Label(info_frame, text=label, font=("Segoe UI",10,"bold"), bg="white", fg="#333333").place(x=10,y=y)
    tk.Label(info_frame, textvariable=var, font=("Segoe UI",10), bg="white", fg="#1565c0").place(x=150,y=y); y+=27
tk.Label(iphone_frame, textvariable=status_var, font=("Segoe UI",10), bg="#f0f2f5", fg="#333333", wraplength=400, justify="left").place(x=245,y=360,width=400,height=55)
diag_frame = tk.Frame(iphone_frame, bg="white", bd=1, relief="solid"); diag_frame.place(x=660,y=10,width=400,height=340)
tk.Label(diag_frame, text="Diagnostics Information", font=("Segoe UI",12,"bold"), bg="#1565c0", fg="white").place(x=0,y=0,width=400,height=30)
health={}; diag_vars={}; y=45
for row in ["Basic Information","Battery Status","Storage Status","Motherboard","Display","Touch ID / Face ID","Camera","Connectivity","Sensors","Power / Charging"]:
    tk.Label(diag_frame, text=row, font=("Segoe UI",10,"bold"), bg="white", fg="#333333").place(x=10,y=y)
    if row in ("Basic Information","Battery Status","Storage Status"):
        lbl=tk.Label(diag_frame, text="Unknown", font=("Segoe UI",10,"bold"), bg="white", fg="#616161"); lbl.place(x=180,y=y); health[row]=lbl
    else:
        v=tk.StringVar(value="Unknown"); diag_vars[row]=v; tk.Label(diag_frame, textvariable=v, font=("Segoe UI",10), bg="white", fg="#616161").place(x=180,y=y)
    y+=28
iphone_buttons=[]; btn_frame=tk.Frame(iphone_frame, bg="#f0f2f5"); btn_frame.place(x=10,y=485,width=1060,height=65)
for i,(txt,cmd) in enumerate([("DETECT DEVICE",lambda:detect_device(True)),("DFU HELPER",lambda:dfu_helper()),("ENTER RECOVERY",lambda:enter_recovery()),("EXIT RECOVERY",lambda:exit_recovery()),("ERASE ALL",lambda:erase_all()),("BYPASS",lambda:bypass_tool()),("RESTART",lambda:restart_device()),("RESTORE",lambda:restore_device())]):
    b=tk.Button(btn_frame, text=txt, font=("Segoe UI",9,"bold"), bg="white", fg="#1565c0", relief="solid", bd=1, command=cmd); b.place(x=i*132,y=5,width=125,height=45); iphone_buttons.append(b)
android_frame=tk.Frame(main, bg="#f0f2f5")
a_status=tk.StringVar(value="Android tab - Press DETECT ANDROID"); a_name=tk.StringVar(value="-"); a_model=tk.StringVar(value="-"); a_android=tk.StringVar(value="-"); a_serial=tk.StringVar(value="-")
tk.Label(android_frame, textvariable=a_status, font=("Segoe UI",11,"bold"), bg="#f0f2f5", fg="#1565c0").place(x=10,y=10)
a_bar_frame=tk.Frame(android_frame, bg="#616161", height=42); a_bar_frame.place(x=10,y=38,width=1020,height=42)
a_bar_var=tk.StringVar(value="NO ANDROID DEVICE CONNECTED  |  COM PORT: -")
a_bar_label=tk.Label(a_bar_frame, textvariable=a_bar_var, font=("Segoe UI",11,"bold"), bg="#616161", fg="white"); a_bar_label.place(x=10,y=9)
tk.Label(android_frame, text="After Download Mode, blue/green screen will appear. Do not disconnect cable.", font=("Segoe UI",10), bg="#f0f2f5").place(x=10,y=95)
tk.Label(android_frame, text="Manual exit: Samsung Volume Down + Power 10 sec. Other phone Power 10 sec.", font=("Segoe UI",10), bg="#f0f2f5").place(x=10,y=125)
tk.Label(android_frame, text="adb.exe and fastboot.exe must be in this tool folder.", font=("Segoe UI",10), bg="#f0f2f5").place(x=10,y=155)
y=200
for label,var in [("Device Name",a_name),("Model",a_model),("Android Version",a_android),("Serial",a_serial)]:
    tk.Label(android_frame, text=label, font=("Segoe UI",11,"bold"), bg="#f0f2f5").place(x=10,y=y); tk.Label(android_frame, textvariable=var, font=("Segoe UI",11), bg="#f0f2f5", fg="#1565c0").place(x=180,y=y); y+=30
for i,(txt,cmd) in enumerate([("DETECT ANDROID",lambda:detect_android()),("DOWNLOAD MODE",lambda:android_download()),("EXIT DOWNLOAD MODE",lambda:android_exit()),("ERASE ALL ANDROID",lambda:android_erase())]):
    tk.Button(android_frame, text=txt, font=("Segoe UI",11,"bold"), bg="white", fg="#1565c0", relief="solid", bd=1, command=cmd).place(x=10,y=340+i*55,width=320,height=45)
FACEID_MODELS={"iPhone10,3","iPhone10,6","iPhone11,2","iPhone11,4","iPhone11,6","iPhone11,8","iPhone12,1","iPhone12,3","iPhone12,5","iPhone13,1","iPhone13,2","iPhone13,3","iPhone13,4","iPhone14,2","iPhone14,3","iPhone14,4","iPhone14,5","iPhone14,7","iPhone14,8","iPhone15,2","iPhone15,3","iPhone15,4","iPhone15,5","iPhone16,1","iPhone16,2"}
MODEL_NAMES={"iPhone3,1":"iPhone 4","iPhone4,1":"iPhone 4S","iPhone5,1":"iPhone 5","iPhone6,1":"iPhone 5s","iPhone7,1":"iPhone 6 Plus","iPhone7,2":"iPhone 6","iPhone8,1":"iPhone 6s","iPhone8,2":"iPhone 6s Plus","iPhone8,4":"iPhone SE (1st)","iPhone9,1":"iPhone 7","iPhone9,3":"iPhone 7","iPhone9,2":"iPhone 7 Plus","iPhone9,4":"iPhone 7 Plus","iPhone10,1":"iPhone 8","iPhone10,3":"iPhone X","iPhone11,8":"iPhone XR","iPhone12,1":"iPhone 11","iPhone12,3":"iPhone 11 Pro","iPhone12,5":"iPhone 11 Pro Max","iPhone12,8":"iPhone SE (2nd)","iPhone13,1":"iPhone 12 mini","iPhone13,2":"iPhone 12","iPhone13,3":"iPhone 12 Pro","iPhone13,4":"iPhone 12 Pro Max","iPhone14,5":"iPhone 13","iPhone14,2":"iPhone 13 Pro","iPhone14,3":"iPhone 13 Pro Max","iPhone15,2":"iPhone 14 Pro","iPhone15,3":"iPhone 14 Pro Max","iPhone16,1":"iPhone 15 Pro","iPhone16,2":"iPhone 15 Pro Max"}
def show_tab(tab):
    if tab=="iphone": android_frame.place_forget(); iphone_frame.place(x=0,y=0,width=1070,height=650)
    else: iphone_frame.place_forget(); android_frame.place(x=0,y=0,width=1070,height=650); a_status.set("Android tab - Press DETECT ANDROID")
def draw_phone():
    phone_canvas.delete("all")
    if current_mode=="NOT CONNECTED":
        phone_canvas.create_rectangle(35,40,185,380,outline="#616161",width=3); phone_canvas.create_rectangle(45,70,175,340,fill="#eeeeee",outline="#616161"); phone_canvas.create_text(110,200,text="No Device",font=("Segoe UI",14,"bold"),fill="#616161"); phone_canvas.create_oval(95,350,125,380,outline="#616161",width=2); return
    phone_canvas.create_rectangle(35,40,185,380,outline="black",width=3)
    color="#1565c0" if current_mode=="NORMAL" else "#c62828" if current_mode=="RECOVERY" else "black"
    phone_canvas.create_rectangle(45,70,175,340,fill=color,outline="black")
    if current_mode=="NORMAL": phone_canvas.create_text(110,110,text=time.strftime("%H:%M"),font=("Segoe UI",20,"bold"),fill="white"); phone_canvas.create_text(110,140,text="iPhone",font=("Segoe UI",11),fill="white")
    elif current_mode=="RECOVERY": phone_canvas.create_text(110,170,text="Recovery Mode",font=("Segoe UI",12,"bold"),fill="white"); phone_canvas.create_text(110,210,text="Connect to\ncomputer",font=("Segoe UI",11),fill="white",justify="center")
    elif current_mode=="DFU": phone_canvas.create_text(110,200,text="DFU Mode",font=("Segoe UI",12,"bold"),fill="white")
    if not is_face_id: phone_canvas.create_oval(95,350,125,380,outline="black",width=2)
    else: phone_canvas.create_rectangle(85,75,135,88,fill="black",outline="black")
def update_buttons():
    for b in iphone_buttons:
        txt=b.cget("text")
        if txt in ("DETECT DEVICE","DFU HELPER"): b.config(state="normal",bg="white",fg="#1565c0",disabledforeground="#37474f"); continue
        if txt=="ENTER RECOVERY": enabled=current_mode=="NORMAL"
        elif txt=="EXIT RECOVERY": enabled=current_mode=="RECOVERY"
        elif txt in ("ERASE ALL","RESTORE"): enabled=current_mode in ("NORMAL","RECOVERY","DFU")
        else: enabled=current_mode=="NORMAL"
        if txt=="ERASE ALL": b.config(state="normal" if enabled else "disabled",bg="#c62828" if enabled else "#cfd8dc",fg="white" if enabled else "#37474f",disabledforeground="#37474f")
        else: b.config(state="normal" if enabled else "disabled",bg="white" if enabled else "#cfd8dc",fg="#1565c0" if enabled else "#37474f",disabledforeground="#37474f")
    draw_phone()
def set_var(var,val): root.after(0, lambda var=var,val=val: var.set(val))
def set_health(key,txt,color="#43a047"):
    if key in health: root.after(0, lambda key=key,txt=txt,color=color: health[key].config(text=txt,fg=color))
def set_bar(text,color): root.after(0, lambda text=text,color=color: (a_bar_var.set(text), a_bar_frame.config(bg=color), a_bar_label.config(bg=color)))
def reset_fields():
    global current_mode; current_mode="NOT CONNECTED"
    for v in [d_name,d_model,d_ios,d_serial,d_ecid,d_imei,d_imei2,d_iccid,d_batlife,d_storage]: v.set("-")
    for lbl in health.values(): lbl.config(text="Unknown",fg="#616161")
    for v in diag_vars.values(): v.set("Unknown")
    mode_var.set("Mode: NOT CONNECTED"); status_var.set("Status: Not connected. Connect phone and press DETECT DEVICE."); update_buttons()
def find_key(d,keys):
    if isinstance(d,dict):
        for k in keys:
            if k in d and d[k] not in (None,""): return d[k]
        for v in d.values():
            r=find_key(v,keys)
            if r is not None: return r
    elif isinstance(d,list):
        for v in d:
            r=find_key(v,keys)
            if r is not None: return r
    return None
def field(obj,names,fallback="-"):
    for n in names:
        try:
            if isinstance(obj,dict) and obj.get(n): return obj.get(n)
            v=getattr(obj,n,None)
            if v: return v
        except Exception: pass
    return fallback
def get_battery(client):
    for key in ["BatteryCurrentCapacity","BatteryChargeCapacity","CurrentCapacity"]:
        try:
            v=client.get_value(domain="com.apple.mobile.battery",key=key)
            if v not in (None,"",0,"0"): return int(float(v))
        except Exception: pass
    return None
def pmd3_cmd(args):
    if getattr(sys, "frozen", False):
        h = os.path.join(BASE, "pmd3.exe")
        if os.path.exists(h): return [h] + args
        return None
    return [sys.executable, "-m", "pymobiledevice3"] + args
def get_windows_apple_info():
    if os.name != "nt": return None
    import re
    dfu_pids = {0x1227,0x1228,0x1229,0x1338}
    rec_pids = {0x1281,0x1290,0x1291,0x1292,0x1293,0x1294}
    try:
        cmd = "Get-PnpDevice -PresentOnly -ErrorAction SilentlyContinue | Where-Object { $_.InstanceId -match 'VID_05AC' } | ForEach-Object { $_.FriendlyName + '|' + $_.InstanceId }"
        out = subprocess.run(["powershell","-NoProfile","-Command",cmd], capture_output=True, text=True, timeout=12, creationflags=subprocess.CREATE_NO_WINDOW).stdout
        for line in out.splitlines():
            m = re.search(r"PID_([0-9A-Fa-f]{4})", line)
            if not m: continue
            pid = int(m.group(1), 16)
            if pid in dfu_pids: mode = "DFU"
            elif pid in rec_pids: mode = "RECOVERY"
            else: continue
            parts = line.split("|",1); name = parts[0].strip() if parts else mode
            serial = parts[1].strip().rsplit("\\",1)[-1] if len(parts)>1 else "-"
            return (mode, serial, name)
    except Exception: pass
    try:
        out = subprocess.run(["pnputil","/enum-devices","/connected"], capture_output=True, text=True, timeout=12).stdout
        for block in out.split("\n\n"):
            m = re.search(r"VID_05AC&PID_([0-9A-Fa-f]{4})", block)
            if not m: continue
            pid = int(m.group(1),16)
            if pid in dfu_pids: mode="DFU"
            elif pid in rec_pids: mode="RECOVERY"
            else: continue
            dm = re.search(r"Device Description:\s*(.+)", block); name = dm.group(1).strip() if dm else mode
            im = re.search(r"Instance ID:\s*(.+)", block); serial = im.group(1).strip().rsplit("\\",1)[-1] if im else "-"
            return (mode, serial, name)
    except Exception: pass
    return None
def detect_device(manual=False):
    global detect_running
    if detect_running: return
    detect_running=True
    def work():
        global current_mode,is_face_id,CURRENT_DEV,detect_running
        try:
            if not HAS_PMD:
                if manual: root.after(0, lambda: messagebox.showerror("Error","pymobiledevice3 not installed. Restart tool."))
                return
            usb_devs=[]
            try:
                from pymobiledevice3.usbmux import list_devices; usb_devs=list_devices() or []
            except Exception: usb_devs=[]
            serial="-"; product="-"; mode="NOT CONNECTED"
            if usb_devs:
                d0=usb_devs[0]; serial=str(field(d0,["serial","udid","SerialNumber","unique_device_id"])); product=str(field(d0,["product_id","product_type","ProductType"])); dm=str(field(d0,["device_mode","mode"],"")).upper(); pid=field(d0,["product_id"],0)
                try: pid=int(pid)
                except Exception: pid=0
                if "DFU" in dm or pid in (0x1227,0x1228,0x1229,0x1338): mode="DFU"
                elif "RECOV" in dm or pid in (0x1290,0x1291,0x1292,0x1293,0x1294,0x1281): mode="RECOVERY"
                else: mode="NORMAL"
            client=None
            try:
                from pymobiledevice3.lockdown import create_using_usbmux; result=create_using_usbmux()
                if hasattr(result,"devices"):
                    lst=result.devices; client=lst[0] if lst else None
                else: client=result
                if client is not None: mode="NORMAL"
            except Exception: client=None
            if client is None and not usb_devs:
                win_info = get_windows_apple_info()
                if win_info:
                    mode = win_info[0]; serial = win_info[1]; product = win_info[2]
                else:
                    root.after(0,reset_fields); return
            if client is None and mode=="NOT CONNECTED": mode="RECOVERY"
            current_mode=mode; CURRENT_DEV=client; version="-"
            if client is not None:
                vals={}
                try: vals=client.all_values or {}
                except Exception: vals={}
                def gv(key,fallback="-"):
                    v=vals.get(key) if isinstance(vals,dict) else None
                    if v in (None,"",0,"0"):
                        try: v=client.get_value(key=key)
                        except Exception: v=None
                    return str(v) if v not in (None,"",0,"0") else fallback
                name=gv("DeviceName","iPhone"); product=gv("ProductType"); serial=gv("SerialNumber",gv("UniqueDeviceID")); version=gv("ProductVersion")
                ecid_raw=gv("UniqueChipID","-")
                try: ecid_txt=format(int(ecid_raw),"X") if ecid_raw!="-" else "-"
                except Exception: ecid_txt=ecid_raw
                imei=gv("InternationalMobileEquipmentIdentity"); imei="-" if imei in ("0","-0") else imei
                imei2=gv("InternationalMobileEquipmentIdentity2","-"); imei2="-" if imei2 in ("0","-0") else imei2
                iccid=gv("IntegratedCircuitCardIdentity"); is_face_id=product in FACEID_MODELS
                model_txt=f"{MODEL_NAMES[product]} ({product})" if product in MODEL_NAMES else product
                set_var(d_name,name); set_var(d_model,model_txt); set_var(d_ios,version); set_var(d_serial,serial); set_var(d_ecid,ecid_txt); set_var(d_imei,imei); set_var(d_imei2,imei2); set_var(d_iccid,iccid)
                bat=get_battery(client)
                if bat is not None:
                    charging=""
                    try:
                        if client.get_value(domain="com.apple.mobile.battery",key="BatteryIsCharging"): charging=" Charging"
                    except Exception: pass
                    set_var(d_batlife,str(bat)+"%" + charging); set_health("Battery Status","Normal")
            else:
                ecid_txt=serial
                try:
                    if str(serial).isdigit(): ecid_txt=format(int(serial),"X")
                except Exception: pass
                model_name="iPhone (DFU Mode)" if mode=="DFU" else "iPhone (Recovery Mode)"
                set_var(d_name,"iPhone"); set_var(d_model,model_name); set_var(d_serial,serial); set_var(d_ecid,ecid_txt)
                set_var(d_ios,"-"); set_var(d_batlife,"- (Not in "+mode+")")
                set_var(diag_vars["Connectivity"],"USB"); set_var(diag_vars["Motherboard"],ecid_txt)
                is_face_id=product in FACEID_MODELS
            set_var(mode_var,"Mode: "+mode); set_var(status_var,"Status: iPhone Connected - "+("Normal" if mode=="NORMAL" else "Recovery" if mode=="RECOVERY" else "DFU")+" Mode"); root.after(0,update_buttons)
            if client is not None and mode=="NORMAL":
                diag={}
                def _diag():
                    nonlocal diag
                    try:
                        from pymobiledevice3.services.diagnostics import DiagnosticsService; diag=DiagnosticsService(client).get_dict() or {}
                    except Exception: diag={}
                t=threading.Thread(target=_diag,daemon=True); t.start(); t.join(3)
                bat2=find_key(diag,["BatteryCurrentCapacity","BatteryChargeCapacity"])
                try:
                    if bat2 is not None: set_var(d_batlife,str(int(float(bat2)))+"%"); set_health("Battery Status","Normal")
                except Exception: pass
                total=find_key(diag,["TotalDiskCapacity","TotalDataAvailable","DataAvailable"]); free=find_key(diag,["FreeDiskSpace","FreeDataAvailable"])
                try:
                    if total: tg=float(total)/(1024**3); set_var(d_storage,f"{float(free)/(1024**3):.1f} GB free of {tg:.1f} GB" if free else f"{tg:.1f} GB"); set_health("Storage Status","Normal")
                except Exception: pass
                cyc=find_key(diag,["CycleCount","BatteryCycleCount"])
                if cyc is not None: set_var(diag_vars["Power / Charging"],str(cyc)+" cycles")
                set_health("Basic Information","Normal")
            elif mode in ("RECOVERY","DFU"): set_health("Basic Information",mode)
            root.after(0,update_buttons)
        finally: detect_running=False
    threading.Thread(target=work,daemon=True).start()
def send_enter_recovery():
    done=False
    try:
        if CURRENT_DEV is not None and hasattr(CURRENT_DEV,"enter_recovery"): CURRENT_DEV.enter_recovery(); done=True
    except Exception: pass
    if not done:
        try:
            exe=shutil.which("ideviceenterrecovery")
            if exe: subprocess.Popen([exe,str(d_serial.get())]); done=True
        except Exception: pass
    if not done:
        cmd = pmd3_cmd(["lockdown","enter-recovery"])
        if cmd:
            try: subprocess.Popen(cmd); done=True
            except Exception: pass
    return done
def enter_recovery():
    if current_mode!="NORMAL": messagebox.showwarning("Enter Recovery","Phone must be in Normal Mode."); return
    if not messagebox.askyesno("Enter Recovery","Enter Recovery Mode automatically from computer?\nContinue?"): return
    set_var(status_var,"Status: Entering Recovery Mode... Do not disconnect cable.")
    done=send_enter_recovery()
    messagebox.showinfo("Enter Recovery","Recovery command sent from computer.\nPhone will restart to Recovery screen." if done else "Auto enter failed. Manual: Volume Up, Volume Down, hold Side until Recovery screen.")
    root.after(3000,lambda:detect_device(True))
def exit_recovery():
    if current_mode!="RECOVERY": messagebox.showwarning("Exit Recovery","Phone must be in Recovery Mode."); return
    if not messagebox.askyesno("Exit Recovery","Exit Recovery Mode and restart iPhone?\nContinue?"): return
    set_var(status_var,"Status: Exiting Recovery Mode... Do not disconnect cable."); done=False
    try:
        exe=shutil.which("irecovery")
        if exe: subprocess.Popen([exe,"-n"]); done=True
    except Exception: pass
    if not done:
        cmd = pmd3_cmd(["recovery","reboot"])
        if cmd:
            try: subprocess.Popen(cmd); done=True
            except Exception: pass
    messagebox.showinfo("Exit Recovery","Exit command sent.\nPhone will restart." if done else "Auto exit failed. Hold Side button until Apple logo to exit."); root.after(3000,lambda:detect_device(True))
def dfu_helper():
    if current_mode=="NOT CONNECTED": messagebox.showwarning("DFU Helper","Connect iPhone first, then press DETECT DEVICE."); return
    if current_mode=="DFU": messagebox.showinfo("DFU Helper","Device is already in DFU Mode."); detect_device(True); return
    if current_mode=="NORMAL":
        if not messagebox.askyesno("DFU Helper","DFU Helper will put device into Recovery automatically, then countdown will start.\nContinue?"): return
    win=tk.Toplevel(root); win.title("DFU Helper"); win.geometry("460x430"); win.configure(bg="white"); win.resizable(False,False)
    tk.Label(win,text="DFU Helper",font=("Segoe UI",16,"bold"),bg="#1565c0",fg="white").place(x=0,y=0,width=460,height=40)
    dev_type=tk.StringVar(value="Face ID")
    tk.Radiobutton(win,text="Face ID",variable=dev_type,value="Face ID",font=("Segoe UI",11),bg="white").place(x=35,y=52)
    tk.Radiobutton(win,text="Home Button",variable=dev_type,value="Home",font=("Segoe UI",11),bg="white").place(x=170,y=52)
    tk.Radiobutton(win,text="iPhone 7/8",variable=dev_type,value="7",font=("Segoe UI",11),bg="white").place(x=325,y=52)
    info_label=tk.Label(win,text="Mode: "+current_mode+"   ECID: "+d_ecid.get()+"   Serial: "+d_serial.get(),font=("Segoe UI",9),bg="#e3f2fd",fg="#1565c0"); info_label.place(x=20,y=82,width=420,height=25)
    progress_label=tk.Label(win,text="Step 0 / 3",font=("Segoe UI",10,"bold"),bg="white",fg="#616161"); progress_label.place(x=180,y=110,width=100,height=20)
    first_text="Device going to Recovery automatically.\nPress START, wait for Recovery screen, then NEXT." if current_mode=="NORMAL" else "Device is in Recovery Mode.\nPress START, then NEXT for countdown."
    instr=tk.Label(win,text=first_text,font=("Segoe UI",12),bg="white",wraplength=400,justify="center"); instr.place(x=30,y=135,width=400,height=65)
    count_label=tk.Label(win,text="",font=("Segoe UI",72,"bold"),bg="white",fg="#c62828"); count_label.place(x=130,y=200,width=200,height=95)
    step=[0]; timer=[None]; counting=[False]; auto_sent=[False]
    def stop_timer():
        if timer[0] is not None:
            try: win.after_cancel(timer[0])
            except Exception: pass
            timer[0]=None
        counting[0]=False
    def countdown(n,done_fn):
        if not win.winfo_exists(): return
        counting[0]=True; count_label.config(text=str(n) if n>0 else "",fg="#c62828")
        if n>0: timer[0]=win.after(1000, lambda: countdown(n-1,done_fn))
        else:
            counting[0]=False
            try:
                import winsound; winsound.Beep(1000,300)
            except Exception: pass
            done_fn()
    def close_and_detect(): stop_timer(); win.destroy(); detect_device(True)
    def poll_dfu():
        if not win.winfo_exists(): return
        if current_mode=="DFU":
            instr.config(text="DFU Mode detected successfully.\nECID: "+d_ecid.get()+"\nSerial: "+d_serial.get()); count_label.config(text="DFU",fg="#2e7d32")
            try:
                import winsound; winsound.Beep(1200,400)
            except Exception: pass
            timer[0]=win.after(1200,close_and_detect); return
        detect_device(False); timer[0]=win.after(2500,poll_dfu)
    def step_done():
        progress_label.config(text="Step 3 / 3"); instr.config(text="Release all buttons.\nNow checking DFU automatically..."); count_label.config(text="DFU",fg="#1565c0"); start_btn.config(text="CHECKING..."); poll_dfu()
    def step3_face():
        progress_label.config(text="Step 2 / 3"); instr.config(text="RELEASE Side button now.\nKEEP holding Volume Down..."); countdown(10,step_done)
    def step3_home():
        progress_label.config(text="Step 2 / 3"); instr.config(text="RELEASE Side button now.\nKEEP holding Home button..."); countdown(5,step_done)
    def step3_7():
        progress_label.config(text="Step 2 / 3"); instr.config(text="RELEASE Power button now.\nKEEP holding Volume Down..."); countdown(5,step_done)
    def step2():
        progress_label.config(text="Step 2 / 3")
        if dev_type.get()=="Face ID": instr.config(text="Now HOLD Side + Volume Down together.\nKeep holding..."); countdown(5,step3_face)
        elif dev_type.get()=="Home": instr.config(text="Now HOLD Side + Home together.\nKeep holding..."); countdown(10,step3_home)
        else: instr.config(text="Now HOLD Power + Volume Down together.\nKeep holding..."); countdown(10,step3_7)
    def send_auto():
        if auto_sent[0] or current_mode!="NORMAL": return
        auto_sent[0]=True; set_var(status_var,"Status: DFU Helper - Entering Recovery automatically..."); send_enter_recovery()
    def start_next():
        if counting[0]: return
        step[0]+=1; stop_timer()
        if step[0]==1: progress_label.config(text="Step 1 / 3"); send_auto(); instr.config(text="Auto Recovery started from computer.\nWait for Recovery screen on phone (cable logo).\nThen press NEXT."); start_btn.config(text="NEXT")
        elif step[0]==2: step2()
        elif step[0]>=3: close_and_detect()
    start_btn=tk.Button(win,text="START",font=("Segoe UI",12,"bold"),bg="#1565c0",fg="white",relief="flat",command=start_next); start_btn.place(x=80,y=340,width=140,height=45)
    tk.Button(win,text="CANCEL",font=("Segoe UI",12,"bold"),bg="#eceff1",fg="#37474f",relief="flat",command=lambda:(stop_timer(),win.destroy())).place(x=240,y=340,width=140,height=45)
    win.protocol("WM_DELETE_WINDOW",lambda:(stop_timer(),win.destroy()))
def do_restore_from_pc():
    set_var(status_var,"Status: Factory reset from computer... Do not disconnect cable.")
    cmd = pmd3_cmd(["restore","--latest"])
    if cmd:
        try: subprocess.Popen(cmd); return True
        except Exception: pass
    return False
def erase_all():
    if current_mode=="NOT CONNECTED": messagebox.showwarning("Erase All","Connect iPhone first, then press DETECT DEVICE."); return
    if not messagebox.askyesno("Erase All","Factory reset iPhone from computer?\nMode: "+current_mode+"\nAll data will be erased. Continue?"): return
    set_var(status_var,"Status: Erasing device from computer... Do not disconnect cable.")
    if current_mode in ("RECOVERY","DFU"):
        ok=do_restore_from_pc(); messagebox.showinfo("Erase All","Factory reset started from computer in "+current_mode+" Mode.\nDevice will erase fully and restart automatically." if ok else "Restore could not start. Check internet and try again."); return
    done=False
    try:
        if CURRENT_DEV is not None and hasattr(CURRENT_DEV,"erase"): CURRENT_DEV.erase(); done=True
    except Exception: pass
    if not done:
        try:
            exe=shutil.which("ideviceerase")
            if exe: subprocess.Popen([exe,"-w"]); done=True
        except Exception: pass
    if done: messagebox.showinfo("Erase All","Factory reset command sent from computer.\nDevice will erase fully and restart automatically.")
    else:
        ok=do_restore_from_pc(); messagebox.showinfo("Erase All","Factory reset started from computer by Restore.\nDevice will erase fully and restart automatically." if ok else "Factory reset could not start. Check internet.")
def bypass_tool(): messagebox.showinfo("Bypass","Bypass is not available in this mode.\nUse DFU Helper and Restore if needed.")
def restart_device():
    done=False
    try:
        if CURRENT_DEV is not None and hasattr(CURRENT_DEV,"reboot"): CURRENT_DEV.reboot(); done=True
    except Exception: pass
    messagebox.showinfo("Restart","Restart command sent." if done else "Hold Side + Volume Up until Apple logo to restart.")
def restore_device():
    if current_mode=="NOT CONNECTED": messagebox.showwarning("Restore","Connect iPhone first, then press DETECT DEVICE."); return
    if not messagebox.askyesno("Restore","Restore iPhone in "+current_mode+" Mode?\nThis will erase and install latest iOS. Continue?"): return
    ok=do_restore_from_pc(); messagebox.showinfo("Restore","Restore started from computer. Do not disconnect cable." if ok else "Restore could not start. Check internet.")
def run_cmd(exe_name,args):
    exe=os.path.join(BASE,exe_name); cmd=[exe if os.path.exists(exe) else exe_name.replace(".exe","")]+args
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=20); return (r.stdout or "")+(r.stderr or "")
    except Exception as e: return str(e)
def get_com_ports():
    try:
        from serial.tools.list_ports import comports; ports=[p.device+" - "+str(p.description) for p in comports()]
        if ports: return ports
    except Exception: pass
    try:
        out=subprocess.run(["powershell","-NoProfile","-Command","Get-CimInstance Win32_SerialPort | ForEach-Object { $_.DeviceID + ' - ' + $_.Name }"],capture_output=True,text=True,timeout=15).stdout
        return [l.strip() for l in out.splitlines() if l.strip()]
    except Exception: return []
def detect_android():
    def work():
        ports=get_com_ports(); com_text=", ".join(ports) if ports else "-"; out=run_cmd("adb.exe",["devices"])
        if "\tdevice" not in out:
            set_bar("COM DEVICE FOUND: "+com_text+"  |  NO ADB DEVICE","#ef6c00") if ports else set_bar("NO ANDROID DEVICE CONNECTED  |  COM PORT: -","#616161")
            root.after(0, lambda: messagebox.showwarning("Android","Android phone not connected.\n\n1. Change USB cable\n2. Unlock phone\n3. USB Debugging ON: Settings > About > tap Build Number 7 times > Developer options > USB debugging\n4. Press Allow on phone")); return
        model=run_cmd("adb.exe",["shell","getprop","ro.product.model"]).strip(); android=run_cmd("adb.exe",["shell","getprop","ro.build.version.release"]).strip(); serial=run_cmd("adb.exe",["shell","getprop","ro.serialno"]).strip()
        set_var(a_status,"Android device detected."); set_var(a_name,model or "Android"); set_var(a_model,model or "-"); set_var(a_android,android or "-"); set_var(a_serial,serial or "-")
        set_bar("ANDROID CONNECTED  |  COM PORT: "+com_text+"  |  SERIAL: "+(serial or "-")+"  |  MODEL: "+(model or "-"),"#2e7d32")
    threading.Thread(target=work,daemon=True).start()
def deduct_credit(): exec("def _f():\n    global CUR_CREDITS\n    if IS_ADMIN:\n        return True\n    users=load_users()\n    if CUR_USER not in users:\n        return True\n    bal=int(users[CUR_USER].get('credits',0))\n    if bal<1:\n        messagebox.showwarning('Credit','Credit illa. Admin kitta vaangunga. Balance: '+str(bal))\n        return False\n    users[CUR_USER]['credits']=bal-1\n    save_users(users)\n    CUR_CREDITS=bal-1\n    messagebox.showinfo('Credit','1 credit koranchiduchu. Balance: '+str(bal-1))\n    return True"); return _f()
def android_download():
    if not messagebox.askyesno("Download Mode","Phone will enter Download Mode. Continue?"): return
    if not deduct_credit(): return
    run_cmd("adb.exe",["reboot","download"]); a_status.set("Download Mode command sent"); messagebox.showinfo("Download Mode","Command sent. Check phone screen.\nSamsung: blue Downloading screen\nOther: Fastboot / Bootloader screen")
def android_exit():
    out=run_cmd("fastboot.exe",["reboot"])
    if "error" in out.lower() or "not found" in out.lower():
        a_status.set("Exit Download Mode - do it manually"); messagebox.showwarning("Exit Download Mode","Manual: Samsung Volume Down + Power 10 sec. Other Power 10 sec.\nThen DETECT ANDROID."); return
    a_status.set("Exit command sent"); messagebox.showinfo("Exit Download Mode","Exit command sent. Phone will restart.")
def android_erase():
    if not messagebox.askyesno("Erase Android","Erase all data on Android phone? Continue?"): return
    messagebox.showinfo("Erase Android","On phone: Settings > General > Transfer or Reset > Erase All Content and Settings")
def ticker_move():
    try:
        x=ticker_canvas.coords(ticker_id)[0]-2; ticker_canvas.coords(ticker_id,340 if x<-320 else x,12)
    except Exception: pass
    root.after(50,ticker_move)
def version_tuple(v):
    try: return tuple(int(x) for x in str(v).strip().lstrip("vV").split("."))
    except Exception: return (0,0,0)
def restart_after_update(path):
    subprocess.Popen([sys.executable, path], cwd=BASE); root.destroy()
def download_update(url, new_ver):
    if not url:
        messagebox.showerror("Update", "Update URL empty in version file."); return
    def work():
        try:
            import urllib.request
            if getattr(sys, "frozen", False):
                exe_name = os.path.basename(sys.executable)
                tmp = os.path.join(BASE, "MaaizFixTool_new.exe")
                urllib.request.urlretrieve(url, tmp)
                with open(tmp, "rb") as f: head = f.read(2)
                if head != b"MZ" or os.path.getsize(tmp) < 1000000: raise Exception("Downloaded exe invalid")
                bat_path = os.path.join(BASE, "update.bat")
                bat_text = '@echo off\r\ntimeout /t 2 /nobreak >nul\r\nmove /y "%~dp0MaaizFixTool_new.exe" "%~dp0' + exe_name + '"\r\nstart "" "%~dp0' + exe_name + '"\r\ndel "%~f0"\r\n'
                with open(bat_path, "w") as f: f.write(bat_text)
                def done():
                    messagebox.showinfo("Update", "Updated to version " + new_ver + ".\nTool restarting...")
                    subprocess.Popen(["cmd", "/c", bat_path], cwd=BASE)
                    root.after(500, root.destroy)
                root.after(0, done); return
            tmp = os.path.join(BASE, "iphone_tool.py.new")
            urllib.request.urlretrieve(url, tmp)
            with open(tmp, encoding="utf-8", errors="ignore") as f: txt = f.read()
            if "MaaizFixTool" not in txt or len(txt) < 5000: raise Exception("Downloaded file invalid")
            cur = os.path.abspath(__file__) if "__file__" in globals() else os.path.join(BASE, "iphone_tool.py")
            try: shutil.copy(cur, cur + ".bak")
            except Exception: pass
            shutil.move(tmp, cur)
            def done_py():
                messagebox.showinfo("Update", "Updated to version " + new_ver + ".\nTool restarting...")
                restart_after_update(cur)
            root.after(0, done_py)
        except Exception as e:
            root.after(0, lambda e=e: messagebox.showerror("Update", "Update failed: " + str(e)))
    threading.Thread(target=work, daemon=True).start()
def check_update(manual=False):
    def work():
        try:
            import urllib.request
            with urllib.request.urlopen(UPDATE_URL, timeout=8) as r:
                data = json.loads(r.read().decode("utf-8"))
            new_ver = str(data.get("version", "")).strip(); dl_url = str(data.get("url", "")).strip(); notes = str(data.get("notes", "")).strip()
            if not new_ver or version_tuple(new_ver) <= version_tuple(VERSION):
                if manual: root.after(0, lambda: messagebox.showinfo("Update", "You are using latest version " + VERSION))
                return
            ignore_file = os.path.join(BASE, "update_ignore.json"); ign = ""
            try:
                with open(ignore_file) as f: ign = json.load(f).get("version", "")
            except Exception: pass
            if ign == new_ver and not manual: return
            def ask():
                if messagebox.askyesno("Update Available", "New version " + new_ver + " available.\nCurrent: " + VERSION + "\n\n" + notes + "\n\nUpdate now?"):
                    download_update(dl_url, new_ver)
                else:
                    try:
                        with open(ignore_file, "w") as f: json.dump({"version": new_ver}, f)
                    except Exception: pass
            root.after(0, ask)
        except Exception as e:
            if manual: root.after(0, lambda e=e: messagebox.showerror("Update", "Update check failed: " + str(e) + "\n\nSet correct UPDATE_URL before release."))
    threading.Thread(target=work, daemon=True).start()
def auto_detect():
    detect_device(False)
    root.after(5000, auto_detect)
update_buttons()
ticker_move()
root.after(500, auto_detect)
root.after(3000, lambda: check_update(False))
def run_cmd(exe_name,args):
    exe=os.path.join(BASE,exe_name); cmd=[exe if os.path.exists(exe) else exe_name.replace(".exe","")]+args
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="ignore",timeout=20); return (r.stdout or "")+(r.stderr or "")
    except Exception as e: return str(e)

def _gp(prop):
    try: return run_cmd("adb.exe",["shell","getprop",prop]).strip()
    except Exception: return ""

def _show_full_info(text):
    w=tk.Toplevel(root); w.title("Full Phone Info"); w.geometry("540x480"); w.configure(bg="white")
    tk.Label(w,text=text,font=("Segoe UI",11),bg="white",fg="#212121",justify="left",anchor="w").pack(padx=20,pady=16,fill="both",expand=True)
    tk.Button(w,text="Close",command=w.destroy,width=16).pack(pady=10)

def _frp_status():
    o=run_cmd("adb.exe",["shell","cmd","persistent_data_block","has-frp-credential-handle"]).strip().lower()
    if o=="true": return "ON (Active)"
    if o=="false": return "OFF (Not Active)"
    v=_gp("ro.boot.frp").lower()
    if v in ("1","on","true"): return "ON (Active)"
    if v in ("0","off","false"): return "OFF (Not Active)"
    return "Unknown"

def _full_info():
    model=_gp("ro.product.model") or "-"
    name=_gp("ro.product.name") or model
    android=_gp("ro.build.version.release") or "-"
    build=_gp("ro.build.display.id") or _gp("ro.build.id") or "-"
    patch=_gp("ro.build.version.security_patch") or "-"
    serial=_gp("ro.serialno") or "-"
    device=_gp("ro.product.device") or "-"
    csc="-"
    for p in ["ro.csc.sales_code","ro.boot.cscid","persist.sys.csc.sales_code","ro.product.csc"]:
        v=_gp(p)
        if v: csc=v; break
    bl_raw=_gp("ro.boot.flash.locked")
    if bl_raw=="1": bl="Locked"
    elif bl_raw=="0": bl="Unlocked"
    else:
        vb=_gp("ro.boot.verifiedbootstate")
        bl="Locked (green)" if vb=="green" else (vb or "-")
    oem=_gp("sys.oem_unlock_allowed")
    oem_txt="Allowed" if oem=="1" else ("Not Allowed" if oem=="0" else (oem or "-"))
    frp=_frp_status()
    bat=run_cmd("adb.exe",["shell","dumpsys","battery"])
    level="-"; bstatus="-"; health="-"
    for line in bat.splitlines():
        s=line.strip()
        if s.startswith("level:"): level=s.split(":",1)[1].strip()+"%"
        elif s.startswith("status:"): bstatus=s.split(":",1)[1].strip()
        elif s.startswith("health:"): health=s.split(":",1)[1].strip()
    stor="-"
    for line in run_cmd("adb.exe",["shell","df","-h","/data"]).splitlines():
        if "/data" in line:
            parts=line.split()
            if len(parts)>=4: stor=parts[3]+" free / "+parts[1]+" total"
    lines=[
        "Device Name : "+name,
        "Model : "+model,
        "Codename : "+device,
        "Android : "+android,
        "Build : "+build,
        "Security Patch : "+patch,
        "CSC : "+csc,
        "Serial : "+serial,
        "",
        "Battery : "+level+" | "+bstatus,
        "Battery Health : "+health,
        "Storage : "+stor,
        "",
        "Bootloader : "+bl,
        "OEM Unlock : "+oem_txt,
        "FRP Lock : "+frp,
    ]
    if frp=="Unknown": lines.append("Samsung na Download Mode la FRP LOCK paarunga")
    return "\n".join(lines),model,android,serial,frp,level

def _run_when_ready(action):
    def ask():
        ok=messagebox.askokcancel("USB Debugging","USB debugging ON illa / phone theriyala.\n\n1. Phone unlock pannunga\n2. Developer options > USB debugging ON pannunga\n3. Phone la Allow click pannunga\n\nOK click panna tool wait pannum. ON aana odane automatic ah work aagum.")
        if ok:
            set_var(a_status,"USB debugging ON panna wait panren...")
            threading.Thread(target=poll,daemon=True).start()
        else:
            set_var(a_status,"Cancelled. M again button click pannunga.")
    def poll():
        for i in range(60):
            if "\tdevice" in run_cmd("adb.exe",["devices"]):
                action(); return
            time.sleep(2)
        root.after(0,lambda: messagebox.showwarning("Android","2 minutes aachu, device innum varala.\nUSB debugging ON pannitu m again click pannunga."))
    def first():
        if "\tdevice" in run_cmd("adb.exe",["devices"]):
            action()
        else:
            root.after(0,ask)
    threading.Thread(target=first,daemon=True).start()

def android_full_info():
    def act():
        text,model,android,serial,frp,level=_full_info()
        set_var(a_status,"Android device detected."); set_var(a_name,model or "Android"); set_var(a_model,model or "-"); set_var(a_android,android or "-"); set_var(a_serial,serial or "-")
        set_bar("ANDROID CONNECTED  |  "+(model or "-")+"  |  FRP: "+frp+"  |  BATTERY: "+level,"#2e7d32")
        root.after(0,lambda t=text: _show_full_info(t))
    _run_when_ready(act)

def detect_android():
    android_full_info()

def android_frp_check():
    def act():
        frp=_frp_status()
        set_var(a_status,"FRP Lock: "+frp)
        msg="FRP Lock: "+frp
        if frp=="Unknown": msg+="\n\nSamsung na Download Mode blue screen la\nFRP LOCK: ON / OFF nu paarunga."
        root.after(0,lambda m=msg: messagebox.showinfo("FRP Lock",m))
    _run_when_ready(act)

def android_usb_check():
    def act():
        set_var(a_status,"USB debugging ON. Device ready.")
        root.after(0,lambda: messagebox.showinfo("USB Debugging","USB debugging ON aayiduchu.\nDevice ready."))
    _run_when_ready(act)

tk.Button(android_frame,text="FULL INFO",command=android_full_info,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=350,y=340,width=220,height=45)
tk.Button(android_frame,text="FRP CHECK",command=android_frp_check,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=350,y=395,width=220,height=45)
tk.Button(android_frame,text="USB DEBUGGING",command=android_usb_check,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=350,y=450,width=220,height=45)
def _credit_ok():
    try:
        users=load_users()
        if CUR_USER not in users: return True
        bal=int(users[CUR_USER].get("credits",0))
    except Exception:
        return True
    if bal<1:
        messagebox.showwarning("Credits","Not enough credits.\nPlease add credits to continue.")
        return False
    return True

def _deduct_after(name):
    try:
        users=load_users()
        if CUR_USER not in users: return
        bal=int(users[CUR_USER].get("credits",0))
        if bal<1: return
        users[CUR_USER]["credits"]=bal-1; save_users(users)
        try: globals()["CUR_CREDITS"]=bal-1
        except Exception: pass
        left=bal-1
    except Exception:
        return
    root.after(0,lambda n=name,l=left: messagebox.showinfo("Credit Deducted",n+" completed.\n1 credit deducted.\nRemaining credits: "+str(l)))

def android_full_info():
    if not _credit_ok(): return
    def act():
        text,model,android,serial,frp,level=_full_info()
        set_var(a_status,"Android device detected."); set_var(a_name,model or "Android"); set_var(a_model,model or "-"); set_var(a_android,android or "-"); set_var(a_serial,serial or "-")
        set_bar("ANDROID CONNECTED  |  "+(model or "-")+"  |  FRP: "+frp+"  |  BATTERY: "+level,"#2e7d32")
        root.after(0,lambda t=text: _show_full_info(t))
        _deduct_after("Full Info")
    _run_when_ready(act)

def detect_android():
    android_full_info()

def android_frp_check():
    if not _credit_ok(): return
    def act():
        frp=_frp_status()
        set_var(a_status,"FRP Lock: "+frp)
        msg="FRP Lock: "+frp
        if frp=="Unknown": msg+="\n\nFor Samsung, check FRP LOCK: ON / OFF on the Download Mode blue screen."
        root.after(0,lambda m=msg: messagebox.showinfo("FRP Lock",m))
        _deduct_after("FRP Check")
    _run_when_ready(act)

def android_download():
    if not messagebox.askyesno("Download Mode","Phone will enter Download Mode. Continue?"): return
    if not _credit_ok(): return
    run_cmd("adb.exe",["reboot","download"]); a_status.set("Download Mode command sent")
    messagebox.showinfo("Download Mode","Command sent. Check phone screen.\nSamsung: blue Downloading screen\nOther: Fastboot / Bootloader screen")
    _deduct_after("Download Mode")

def android_exit():
    if not _credit_ok(): return
    out=run_cmd("fastboot.exe",["reboot"])
    if "error" in out.lower() or "not found" in out.lower():
        a_status.set("Exit Download Mode - do it manually"); messagebox.showwarning("Exit Download Mode","Manual: Samsung Volume Down + Power 10 sec. Other Power 10 sec.\nThen DETECT ANDROID."); return
    a_status.set("Exit command sent")
    messagebox.showinfo("Exit Download Mode","Exit command sent. Phone will restart.")
    _deduct_after("Exit Download Mode")

tk.Button(android_frame,text="FULL INFO",command=android_full_info,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=350,y=340,width=220,height=45)
tk.Button(android_frame,text="FRP CHECK",command=android_frp_check,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=350,y=395,width=220,height=45)
def _show_full_info(text):
    w=tk.Toplevel(root); w.title("Full Phone Info"); w.geometry("560x580"); w.configure(bg="white")
    tk.Label(w,text=text,font=("Segoe UI",11),bg="white",fg="#212121",justify="left",anchor="w").pack(padx=20,pady=16,fill="both",expand=True)
    tk.Button(w,text="Close",command=w.destroy,width=16).pack(pady=10)

def _full_info():
    model=_gp("ro.product.model") or "-"
    name=_gp("ro.product.name") or model
    android=_gp("ro.build.version.release") or "-"
    build=_gp("ro.build.display.id") or _gp("ro.build.id") or "-"
    patch=_gp("ro.build.version.security_patch") or "-"
    serial=_gp("ro.serialno") or "-"
    device=_gp("ro.product.device") or "-"
    csc="-"
    for p in ["ro.csc.sales_code","ro.boot.cscid","persist.sys.csc.sales_code","ro.product.csc"]:
        v=_gp(p)
        if v: csc=v; break
    bl_raw=_gp("ro.boot.flash.locked")
    if bl_raw=="1": bl="Locked"
    elif bl_raw=="0": bl="Unlocked"
    else:
        vb=_gp("ro.boot.verifiedbootstate")
        bl="Locked (green)" if vb=="green" else (vb or "-")
    oem=_gp("sys.oem_unlock_allowed")
    oem_txt="Allowed" if oem=="1" else ("Not Allowed" if oem=="0" else (oem or "-"))
    frp=_frp_status()
    bootloader=_gp("ro.bootloader") or _gp("ro.build.version.bootloader") or _gp("ro.boot.bootloader") or "-"
    bit=bootloader[8] if len(bootloader)>8 and bootloader[8].isdigit() else "-"
    kgstate=_gp("ro.boot.kgstate")
    kg_low=kgstate.lower()
    if "inactive" in kg_low or "complete" in kg_low or "unlock" in kg_low: kg_txt="INACTIVE (Unlocked)"
    elif "active" in kg_low: kg_txt="ACTIVE (Locked)"
    elif kgstate: kg_txt=kgstate
    else: kg_txt="Unknown (Check KG LOCK in Download Mode)"
    if kgstate: kg_txt+=" ["+kgstate+"]"
    kgcolor=_gp("ro.boot.kg_color_state")
    warranty=_gp("ro.boot.warranty_bit")
    props_all=run_cmd("adb.exe",["shell","getprop"])
    mdm_props=[l.strip()[:70] for l in props_all.splitlines() if "mdm" in l.lower()]
    mdm_owner="-"
    for line in run_cmd("adb.exe",["shell","dumpsys","device_policy"]).splitlines():
        low=line.lower()
        if "device owner" in low or "profile owner" in low:
            mdm_owner=line.strip(); break
    if mdm_owner!="-": mdm_txt="Present - "+mdm_owner
    elif mdm_props: mdm_txt="Present - "+mdm_props[0]
    else: mdm_txt="Not Found"
    bat=run_cmd("adb.exe",["shell","dumpsys","battery"])
    level="-"; bstatus="-"; health="-"
    for line in bat.splitlines():
        s=line.strip()
        if s.startswith("level:"): level=s.split(":",1)[1].strip()+"%"
        elif s.startswith("status:"): bstatus=s.split(":",1)[1].strip()
        elif s.startswith("health:"): health=s.split(":",1)[1].strip()
    stor="-"
    for line in run_cmd("adb.exe",["shell","df","-h","/data"]).splitlines():
        if "/data" in line:
            parts=line.split()
            if len(parts)>=4: stor=parts[3]+" free / "+parts[1]+" total"
    lines=[
        "Device Name : "+name,
        "Model : "+model,
        "Codename : "+device,
        "Android : "+android,
        "Build : "+build,
        "Security Patch : "+patch,
        "CSC : "+csc,
        "Serial : "+serial,
        "",
        "Battery : "+level+" | "+bstatus,
        "Battery Health : "+health,
        "Storage : "+stor,
        "",
        "Bootloader Lock : "+bl,
        "Bootloader : "+bootloader+" | BIT: "+bit,
        "OEM Unlock : "+oem_txt,
        "FRP Lock : "+frp,
        "KG Info : "+kg_txt,
    ]
    if kgcolor: lines.append("KG Color State : "+kgcolor)
    if warranty in ("0","1"): lines.append("Warranty Bit : "+warranty+(" (Tripped)" if warranty=="1" else " (Intact)"))
    lines.append("MDM Info : "+mdm_txt)
    if frp=="Unknown": lines.append("For Samsung, check FRP LOCK in Download Mode")
    return "\n".join(lines),model,android,serial,frp,level
def detect_android():
    def act():
        model=_gp("ro.product.model") or "-"
        android=_gp("ro.build.version.release") or "-"
        serial=_gp("ro.serialno") or "-"
        set_var(a_status,"Android device detected."); set_var(a_name,model); set_var(a_model,model); set_var(a_android,android); set_var(a_serial,serial)
        set_bar("ANDROID CONNECTED  |  "+model+"  |  SERIAL: "+serial,"#2e7d32")
    _run_when_ready(act)
def _adb_long(args):
    exe=os.path.join(BASE,"adb.exe"); cmd=[exe if os.path.exists(exe) else "adb"]+args
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",errors="ignore",timeout=600,creationflags=NO_WINDOW); return (r.stdout or "")+(r.stderr or "")
    except Exception as e: return str(e)

def _show_list(title,text):
    w=tk.Toplevel(root); w.title(title); w.geometry("500x550"); w.configure(bg="white")
    f=tk.Frame(w); f.pack(fill="both",expand=True,padx=10,pady=10)
    sb=tk.Scrollbar(f); sb.pack(side="right",fill="y")
    t=tk.Text(f,font=("Consolas",10),yscrollcommand=sb.set); t.pack(side="left",fill="both",expand=True); sb.config(command=t.yview)
    t.insert("1.0",text); t.config(state="disabled")
    tk.Button(w,text="Close",command=w.destroy,width=16).pack(pady=8)

def android_screenshot():
    def act():
        out_name="screenshot_"+time.strftime("%H%M%S")+".png"
        run_cmd("adb.exe",["shell","screencap","-p","/sdcard/maaiz_shot.png"])
        run_cmd("adb.exe",["pull","/sdcard/maaiz_shot.png",os.path.join(BASE,out_name)])
        run_cmd("adb.exe",["shell","rm","/sdcard/maaiz_shot.png"])
        if os.path.exists(os.path.join(BASE,out_name)):
            set_var(a_status,"Screenshot saved: "+out_name)
            root.after(0,lambda n=out_name: messagebox.showinfo("Screenshot","Screenshot saved.\n"+n))
        else:
            root.after(0,lambda: messagebox.showwarning("Screenshot","Screenshot failed.\nIf phone is locked, unlock the phone first."))
    _run_when_ready(act)

def android_install_apk():
    from tkinter import filedialog
    path=filedialog.askopenfilename(title="Select APK",filetypes=[("APK files","*.apk")])
    if not path: return
    def act():
        set_var(a_status,"Installing APK...")
        r=_adb_long(["install","-r",path])
        if "success" in r.lower():
            set_var(a_status,"APK installed.")
            root.after(0,lambda: messagebox.showinfo("Install APK","APK installed successfully."))
        else:
            root.after(0,lambda x=r[:200]: messagebox.showwarning("Install APK","APK install failed.\n"+x))
    _run_when_ready(act)

def android_app_list():
    def act():
        out=run_cmd("adb.exe",["shell","pm","list","packages"])
        pkgs=sorted([l.replace("package:","").strip() for l in out.splitlines() if l.strip().startswith("package:")])
        text="\n".join(pkgs)+"\n\nTotal Apps: "+str(len(pkgs))
        set_var(a_status,"Apps found: "+str(len(pkgs)))
        root.after(0,lambda t=text: _show_list("App List",t))
    _run_when_ready(act)

def android_pull_file():
    from tkinter import simpledialog
    phone_path=simpledialog.askstring("Pull File","Phone file path podunga:\nExample: /sdcard/DCIM/Camera/IMG_1234.jpg")
    if not phone_path: return
    dest=os.path.join(BASE,os.path.basename(phone_path.rstrip("/")) or "file")
    def act():
        set_var(a_status,"Pulling file...")
        r=_adb_long(["pull",phone_path,dest])
        if os.path.exists(dest):
            root.after(0,lambda d=dest: messagebox.showinfo("Pull File","File saved.\n"+d))
        else:
            root.after(0,lambda x=r[:200]: messagebox.showwarning("Pull File","Pull failed. Check path.\n"+x))
    _run_when_ready(act)

def _do_reboot(mode,label):
    def act():
        if mode: run_cmd("adb.exe",["reboot",mode])
        else: run_cmd("adb.exe",["reboot"])
        set_var(a_status,label+" command sent.")
        root.after(0,lambda l=label: messagebox.showinfo(l,"Command sent. Check phone screen."))
    _run_when_ready(act)

def android_reboot(): _do_reboot("","Reboot")
def android_recovery(): _do_reboot("recovery","Recovery Mode")
def android_fastboot(): _do_reboot("bootloader","Fastboot Mode")

def _dial(code,label):
    def act():
        run_cmd("adb.exe",["shell","am","start","-a","android.intent.action.DIAL","-d","tel:"+code])
        set_var(a_status,label+" sent to phone.")
        root.after(0,lambda l=label: messagebox.showinfo(l,"Code sent to phone.\nPress Call on the phone."))
    _run_when_ready(act)

def android_test_menu(): _dial("*%230*%23","Test Menu")
def android_imei_code(): _dial("*%2306%23","IMEI Code")
def android_version_code(): _dial("*%231234%23","Version Code")

def android_network_info():
    def act():
        simop=_gp("gsm.sim.operator.alpha") or _gp("gsm.operator.alpha") or "-"
        nettype=_gp("gsm.network.type") or "-"
        baseband=_gp("gsm.version.baseband") or "-"
        ril=_gp("ro.build.version.ril") or "-"
        text="SIM Operator : "+simop+"\nNetwork Type : "+nettype+"\nBaseband : "+baseband+"\nRIL Version : "+ril
        set_var(a_status,"Network info ready.")
        root.after(0,lambda t=text: _show_full_info(t))
    _run_when_ready(act)

def android_stay_awake():
    def act():
        run_cmd("adb.exe",["shell","svc","power","stayawake","true"])
        run_cmd("adb.exe",["shell","settings","put","system","screen_off_timeout","2147483647"])
        set_var(a_status,"Stay Awake ON.")
        root.after(0,lambda: messagebox.showinfo("Stay Awake","Stay Awake is ON.\nScreen will stay on while USB is connected."))
    _run_when_ready(act)

def android_wake_screen():
    def act():
        run_cmd("adb.exe",["shell","input","keyevent","224"])
        run_cmd("adb.exe",["shell","wm","dismiss-keyguard"])
        set_var(a_status,"Wake command sent.")
        root.after(0,lambda: messagebox.showinfo("Wake Screen","Wake command sent.\nCheck the phone screen."))
    _run_when_ready(act)

tk.Button(android_frame,text="SCREENSHOT",command=android_screenshot,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=590,y=340,width=220,height=45)
tk.Button(android_frame,text="INSTALL APK",command=android_install_apk,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=590,y=395,width=220,height=45)
tk.Button(android_frame,text="APP LIST",command=android_app_list,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=590,y=450,width=220,height=45)
tk.Button(android_frame,text="PULL FILE",command=android_pull_file,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=590,y=505,width=220,height=45)
tk.Button(android_frame,text="REBOOT",command=android_reboot,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=820,y=340,width=220,height=45)
tk.Button(android_frame,text="RECOVERY",command=android_recovery,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=820,y=395,width=220,height=45)
tk.Button(android_frame,text="FASTBOOT",command=android_fastboot,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=820,y=450,width=220,height=45)
tk.Button(android_frame,text="TEST MENU",command=android_test_menu,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=820,y=505,width=220,height=45)
tk.Button(android_frame,text="WAKE SCREEN",command=android_wake_screen,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=10,y=560,width=320,height=45)
tk.Button(android_frame,text="STAY AWAKE",command=android_stay_awake,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=350,y=560,width=220,height=45)
tk.Button(android_frame,text="NETWORK INFO",command=android_network_info,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=590,y=560,width=220,height=45)
tk.Button(android_frame,text="IMEI CODE",command=android_imei_code,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=820,y=560,width=220,height=45)
tk.Button(android_frame,text="VERSION CODE",command=android_version_code,font=("Segoe UI",11,"bold"),bg="white",fg="#1565c0",relief="solid",bd=1).place(x=10,y=615,width=320,height=45)
root.mainloop()