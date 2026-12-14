import os
import uuid
import pytest
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE = os.getenv('BASE_URL', 'http://localhost')


def wait_for_navigation(browser, previous_page):
    WebDriverWait(browser, 10).until(EC.staleness_of(previous_page))
    WebDriverWait(browser, 10).until(
        lambda driver: driver.execute_script('return document.readyState') == 'complete')


def submit(browser, button):
    previous_page = browser.find_element(By.TAG_NAME, 'html')
    button.click()
    wait_for_navigation(browser, previous_page)


@pytest.fixture
def browser():
    options = webdriver.ChromeOptions()
    for flag in ['--headless=new', '--no-sandbox', '--disable-dev-shm-usage', '--window-size=1280,900']:
        options.add_argument(flag)
    options.binary_location = '/usr/bin/google-chrome'
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(3)
    driver.get(BASE)
    yield driver
    driver.quit()


@pytest.fixture
def prefix(browser):
    value = 'test-' + uuid.uuid4().hex[:10]
    yield value
    browser.get(BASE + '/?q=' + value)
    task_ids = [row.get_attribute('data-id') for row in browser.find_elements(By.CSS_SELECTOR, 'article.task')]
    for task_id in task_ids:
        previous_page = browser.find_element(By.TAG_NAME, 'html')
        browser.execute_script('''const f=document.createElement('form');
            f.method='post';f.action=arguments[0];document.body.appendChild(f);f.submit();''',
            '/tasks/' + task_id + '/delete')
        wait_for_navigation(browser, previous_page)
    # Cleanup only this test's UUID-prefixed data, including edited task names.


def add(browser, title):
    field = browser.find_element(By.CSS_SELECTOR, '#add-form input')
    field.send_keys(title)
    submit(browser, browser.find_element(By.CSS_SELECTOR, '#add-form button'))


def row(browser, title):
    return browser.find_element(By.XPATH, '//article[strong[text()="' + title + '"]]')


def filter_tasks(browser, query, status='all'):
    field = browser.find_element(By.NAME, 'q')
    field.clear()
    field.send_keys(query)
    Select(browser.find_element(By.NAME, 'status')).select_by_value(status)
    submit(browser, browser.find_element(By.CSS_SELECTOR, '#filter-form button'))


def test_01_page_title(browser):
    assert browser.title == 'Task Desk'


def test_02_heading(browser):
    assert browser.find_element(By.TAG_NAME, 'h1').text == 'Task Desk'


def test_03_create_task(browser, prefix):
    add(browser, prefix)
    assert row(browser, prefix).find_element(By.CLASS_NAME, 'badge').text == 'Active'


def test_04_persistence_after_refresh(browser, prefix):
    add(browser, prefix)
    browser.refresh()
    assert row(browser, prefix).is_displayed()


def test_05_complete_task(browser, prefix):
    add(browser, prefix)
    submit(browser, row(browser, prefix).find_element(By.CSS_SELECTOR, 'form[action$="toggle"] button'))
    assert row(browser, prefix).find_element(By.CLASS_NAME, 'badge').text == 'Completed'


def test_06_reopen_task(browser, prefix):
    add(browser, prefix)
    for _ in range(2):
        submit(browser, row(browser, prefix).find_element(By.CSS_SELECTOR, 'form[action$="toggle"] button'))
    assert row(browser, prefix).find_element(By.CLASS_NAME, 'badge').text == 'Active'


def test_07_edit_task(browser, prefix):
    add(browser, prefix)
    field = row(browser, prefix).find_element(By.CSS_SELECTOR, '.edit input')
    field.clear()
    field.send_keys(prefix + '-edited')
    submit(browser, row(browser, prefix).find_element(By.CSS_SELECTOR, '.edit button'))
    assert row(browser, prefix + '-edited').is_displayed()


def test_08_delete_task(browser, prefix):
    add(browser, prefix)
    submit(browser, row(browser, prefix).find_element(By.CSS_SELECTOR, 'form[action$="delete"] button'))
    filter_tasks(browser, prefix)
    assert browser.find_element(By.ID, 'empty').is_displayed()


def test_09_search_matches(browser, prefix):
    add(browser, prefix)
    filter_tasks(browser, prefix)
    assert len(browser.find_elements(By.CSS_SELECTOR, 'article.task')) == 1
    assert row(browser, prefix).is_displayed()


def test_10_search_no_matches(browser, prefix):
    filter_tasks(browser, prefix)
    assert 'No tasks found' in browser.find_element(By.ID, 'empty').text


def test_11_active_filter(browser, prefix):
    add(browser, prefix + '-active')
    add(browser, prefix + '-done')
    submit(browser, row(browser, prefix + '-done').find_element(By.CSS_SELECTOR, 'form[action$="toggle"] button'))
    filter_tasks(browser, prefix, 'active')
    assert [x.text for x in browser.find_elements(By.CLASS_NAME, 'task-title')] == [prefix + '-active']


def test_12_completed_filter(browser, prefix):
    add(browser, prefix)
    submit(browser, row(browser, prefix).find_element(By.CSS_SELECTOR, 'form[action$="toggle"] button'))
    filter_tasks(browser, prefix, 'done')
    assert row(browser, prefix).find_element(By.CLASS_NAME, 'badge').text == 'Completed'


def test_13_empty_title_rejected(browser):
    field = browser.find_element(By.CSS_SELECTOR, '#add-form input')
    browser.find_element(By.CSS_SELECTOR, '#add-form button').click()
    assert browser.execute_script('return arguments[0].validity.valueMissing', field)


def test_14_whitespace_rejected(browser):
    add(browser, '   ')
    assert 'Title must contain' in browser.find_element(By.TAG_NAME, 'body').text


def test_15_maximum_title(browser, prefix):
    title = prefix + 'x' * (120 - len(prefix))
    add(browser, title)
    assert row(browser, title).is_displayed()


def test_16_html_is_escaped(browser, prefix):
    title = prefix + '<script>window.injected=true</script>'
    add(browser, title)
    assert row(browser, title).is_displayed()
    assert browser.execute_script('return window.injected === undefined')


def test_17_trim_title(browser, prefix):
    add(browser, '  ' + prefix + '  ')
    assert row(browser, prefix).is_displayed()


def test_18_task_count(browser, prefix):
    add(browser, prefix + '-one')
    add(browser, prefix + '-two')
    filter_tasks(browser, prefix)
    assert browser.find_element(By.ID, 'count').text == '2 task(s) shown'
