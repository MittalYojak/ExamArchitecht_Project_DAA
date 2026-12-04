"""Create individual local accounts. First-time passwords are printed once."""
import argparse
from backend.storage import init,create_user
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=['demo','user'])
    p.add_argument('--login');p.add_argument('--role',choices=['student','faculty','admin']);p.add_argument('--identity')
    a=p.parse_args();init()
    if a.command=='user' and not all((a.login,a.role,a.identity)):p.error('user requires --login, --role and --identity')
    accounts=[('admin','admin','admin'),('student','student','S00001'),('faculty','faculty','F001')] if a.command=='demo' else [(a.login,a.role,a.identity)]
    for name,role,identity in accounts:
        password=create_user(name,role,identity);print(name, password or '(existing account)')
