"""Launch an isolated service, then exercise the actual JavaScript dashboards in Chromium."""
import os,subprocess,sys,tempfile,time
from urllib.request import urlopen
from playwright.sync_api import sync_playwright,expect
from backend.storage import create_user,init

def main():
    with tempfile.TemporaryDirectory() as tmp:
        os.environ['EXAM_STATE']=tmp
        init();password=create_user('demo','admin','admin');student=create_user('learner','student','S00001')
        proc=subprocess.Popen([sys.executable,'-m','uvicorn','backend.main:app','--port','18241'])
        try:
            for _ in range(100):
                try:urlopen('http://127.0.0.1:18241/',timeout=.5).close();break
                except OSError:time.sleep(.1)
            with sync_playwright() as p:
                browser=p.chromium.launch()
                page=browser.new_page();errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto('http://127.0.0.1:18241')
                def sign(who,pw):
                    page.get_by_label('Username').fill(who);page.get_by_label('Password').fill(pw)
                    page.get_by_role('button',name='Sign in',exact=True).click()
                def click(name):page.get_by_role('button',name=name,exact=True).click()
                sign('demo',password);click('Save current draft')
                click('Conflict explorer');expect(page.locator('canvas')).to_be_visible()
                click('Scheduling studio');page.locator('#seconds').fill('0.6');click('Generate timetable')
                for step in ['Validate','Approve','Publish']:click(step)
                expect(page.locator('#version')).to_contain_text('Published')
                click('Timetable calendar');expect(page.locator('#calendar tbody tr')).to_have_count(10)
                click('Seating planner');expect(page.locator('.seatgrid')).to_be_visible()
                click('Reports centre')
                with page.expect_download() as dl:page.get_by_role('link',name='CSV').first.click()
                assert dl.value.suggested_filename=='timetable.csv'
                click('Disruption centre');click('Create repair draft');click('Generate repaired version')
                expect(page.get_by_role('button',name='Validate',exact=True)).to_be_visible(timeout=15000)
                click('Sign out');sign('learner',student);expect(page.locator('#page tbody tr').first).to_be_visible()
                assert not errors,errors
                browser.close()
        finally:
            proc.terminate();proc.wait(timeout=10)
if __name__=='__main__':main()
