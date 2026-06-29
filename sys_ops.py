# sys_ops.py
import subprocess
import os
import winreg # Windows Qeydiyyat Kitabı üçün kitabxana

def run_cmd(cmd):
    """Sistem əmrlərini təhlükəsiz icra edir"""
    res = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return res.returncode == 0, res.stdout.decode('utf-8', errors='ignore'), res.stderr.decode('utf-8', errors='ignore')

def hide_user_from_lock_screen(username):
    """İstifadəçini Giriş Ekranından (Lock Screen) tamamilə gizlədir"""
    try:
        # Windows-da istifadəçiləri gizlətmək üçün xüsusi Registry yolu
        reg_path = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon\SpecialAccounts\UserList"
        
        # Əgər 'SpecialAccounts\UserList' qovluqları yoxdursa, onları yaradırıq
        key = winreg.CreateKeyEx(winreg.HKEY_LOCAL_MACHINE, reg_path, 0, winreg.KEY_SET_VALUE)
        
        # İstifadəçi adını yazıb dəyərini 0 təyin edirik (0 = Gizli, 1 = Görünən)
        winreg.SetValueEx(key, username, 0, winreg.REG_DWORD, 0)
        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"Gizlətmə xətası: {str(e)}")
        return False

def get_system_groups_and_users():
    """Sistemdəki bütün yerli qrupları və onların üzvlərini oxuyur"""
    data = {}
    success, out, _ = run_cmd("net localgroup")
    if not success:
        return data

    lines = out.split('\n')
    start_parsing = False
    groups = []

    for line in lines:
        if "---" in line:
            start_parsing = True
            continue
        if start_parsing:
            line = line.strip()
            if line and not line.startswith("The command completed"):
                if line.startswith('*'):
                    line = line[1:]
                groups.append(line)

    for group in groups:
        data[group] = []
        s_g, out_g, _ = run_cmd(f'net localgroup "{group}"')
        if s_g:
            g_lines = out_g.split('\n')
            g_start = False
            for g_line in g_lines:
                if "---" in g_line:
                    g_start = True
                    continue
                if g_start:
                    g_line = g_line.strip()
                    if g_line and not g_line.startswith("The command completed"):
                        data[group].append(g_line)
    return data

def provision_windows_structure(groups_data):
    """Pəncərədən gələn dinamik qovluq və istifadəçi strukturunu Windows-da yaradır"""
    logs = []

    for group, info in groups_data.items():
        folder_path = info['folder']
        users = info['users']

        # 1. Qrupu yarat
        suc, _, err = run_cmd(f'net localgroup "{group}" /add')
        if suc or "already exists" in err or "существует" in err:
            logs.append(f"📦 Qrup hazır: {group}")
        else:
            logs.append(f"❌ Qrup xətası ({group}): {err.strip()}")
            continue

        # 2. İstifadəçiləri yarat, qrupa əlavə et və LOCK SCREEN-DƏ GİZLƏT
        for u_info in users:
            u, p = u_info['user'], u_info['pass']
            suc, _, err = run_cmd(f'net user "{u}" "{p}" /add')
            if suc or "already exists" in err or "существует" in err:
                logs.append(f"  👤 İstifadəçi hazır: {u}")
            else:
                logs.append(f"  ❌ İstifadəçi xətası ({u}): {err.strip()}")
                continue

            # Qrupa əlavə etmək
            run_cmd(f'net localgroup "{group}" "{u}" /add')
            
            # 🔥 YENİ: İstifadəçini giriş ekranından avtomatik gizlədirik
            if hide_user_from_lock_screen(u):
                logs.append(f"  🔒 {u} giriş ekranından gizlədildi.")
            else:
                logs.append(f"  ⚠️ {u} gizlədilə bilmədi (Registry xətası).")

        # 3. Qovluq və Paylaşım işləri
        if not os.path.exists(folder_path):
            try:
                os.makedirs(folder_path)
            except Exception as e:
                logs.append(f"❌ Qovluq yaradıla bilmadi ({folder_path}): {str(e)}")
                continue

        run_cmd(f'net share "{group}"="{folder_path}" /grant:"{group}",change')
        run_cmd(f'icacls "{folder_path}" /grant:r "{group}":(OI)(CI)M /T')
        logs.append(f"📂 Qovluq şəbəkəyə açıldı: {folder_path} -> Share: {group}")

    return logs
