#!/usr/bin/env python3
"""GitHub Actions 表单 → 修改 accounts.json（添加/改密码/改到期/删除）"""
import base64, hashlib, json, os, re, sys
from datetime import date

ACTION = (os.environ.get('ACTION') or '').strip()
USER = (os.environ.get('USERNAME') or '').strip()
PWD = os.environ.get('PASSWORD') or ''
EXP = (os.environ.get('EXPIRY') or '').strip()

PATH = 'accounts.json'
d = json.load(open(PATH, encoding='utf-8'))
users = d.setdefault('users', [])


def find(name):
    for i, u in enumerate(users):
        if str(u.get('u', '')).lower() == name.lower():
            return i, u
    return None, None


def mk(pwd):
    salt = base64.b64encode(os.urandom(8)).decode()
    h = base64.b64encode(hashlib.sha512((salt + ':' + pwd).encode()).digest()).decode()
    return salt, h


def valid_date(s):
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', s):
        return False
    try:
        date.fromisoformat(s); return True
    except Exception:
        return False


if not USER:
    sys.exit('用户名不能为空')

if ACTION == 'add':
    if find(USER)[0] is not None:
        sys.exit('账号已存在: ' + USER + '，要改请用 update')
    if len(PWD) < 6:
        sys.exit('新增账号的密码至少 6 位')
    if not valid_date(EXP):
        sys.exit('到期日必须是 YYYY-MM-DD，例如 2027-06-30')
    salt, h = mk(PWD)
    users.append({'u': USER, 'salt': salt, 'hash': h, 'exp': EXP, 'note': 'github-action'})
    print('已添加账号', USER, '到期', EXP)

elif ACTION == 'update':
    i, u = find(USER)
    if i is None:
        sys.exit('找不到账号: ' + USER)
    changed = []
    if PWD:
        if len(PWD) < 6:
            sys.exit('密码至少 6 位')
        u['salt'], u['hash'] = mk(PWD); changed.append('密码')
    if EXP:
        if not valid_date(EXP):
            sys.exit('到期日必须是 YYYY-MM-DD，例如 2027-06-30')
        u['exp'] = EXP; changed.append('到期日->' + EXP)
    if not changed:
        sys.exit('没有填写要修改的内容：请填新密码或到期日')
    print('已修改', USER, '：', '、'.join(changed))

elif ACTION == 'delete':
    i, u = find(USER)
    if i is None:
        sys.exit('找不到账号: ' + USER)
    users.pop(i)
    print('已删除账号', USER)
else:
    sys.exit('未知操作: ' + ACTION)

d['updated'] = date.today().isoformat()
json.dump(d, open(PATH, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print('accounts.json 已更新，共', len(users), '个账号')
