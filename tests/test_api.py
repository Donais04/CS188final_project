from urllib import response

from final_project.app import create_app
from final_project.db import changeDB
from final_project.compiler import Compiler
from final_project import sessions
from final_project.customSyntaxError import MipsSyntaxError
from final_project.auth import validate_username, validate_password
import pytest

@pytest.fixture
def offline_client(monkeypatch):
    """A test client that never touches Azure SQL or the real joke API."""
    app = create_app()
    app.testing = True
    monkeypatch.delenv("AZURE_SQL_CONNECTIONSTRING", raising=False) # keeps tests off the real database
    with app.test_client() as client:
        yield client


def test_hello(offline_client):
    response = offline_client.get('/')
    assert response.status_code == 200
    assert b"No output yet..." in response.data #main page loads with the empty output console

def test_register(offline_client):
    response = offline_client.post('/register', json={'password': 'testpass123'}) #testing missing some
    assert response.status_code == 400
    assert response.json == {'message': 'Missing required field: username'}

    response = offline_client.post('/register', json={'username': 'testuser', 'password': '1', 'displayName': 'aaa'}) #test bad password
    assert response.status_code == 400
    assert response.json == {'message': 'Password must be at least 4 characters with no spaces'}

    response = offline_client.post('/register', json={'username': 1, 'password': 'testpass123', 'displayName': 'aaa'}) #test wrong type
    assert response.status_code == 400
    assert response.json == {'message': 'Missing required field: username'}

    response = offline_client.post('/register', json={'username': 'testuser', 'password': 'testpass123', 'displayName': ['aaa','bbb']}) #test wrong type
    assert response.status_code == 400
    assert response.json == {'message': 'Missing required field: displayName'}

def run(program):
    """Run a MIPS program and return the simulator. Onlt used for testing"""
    compiler = Compiler()
    compiler.compile(program)
    return compiler

def reg(compiler, name):
    """Return a registers value as a signed number."""
    return compiler.get_signed_value(compiler.get_registers()[name].get_value())


def test_li():
    c = run("li $t0 10") #test loading a positive number
    assert reg(c, "$t0") == 10

    c = run("li $t0 -17") #test loading a negative number
    assert reg(c, "$t0") == -17

def test_add_sub():
    c = run("li $t0 10\r\nli $t1 5\r\nadd $t2 $t0 $t1\r\nsub $t3 $t1 $t0")
    assert reg(c, "$t2") == 15 
    assert reg(c, "$t3") == -5

def test_addi():
    c = run("li $t0 10\r\naddi $t1 $t0 -3")
    assert reg(c, "$t1") == 7

def test_overflow_wraps():
    c = run("li $t0 4294967295\r\naddi $t1 $t0 1") 
    assert c.get_registers()["$t1"].get_value() == 0

def test_mul():
    c = run("li $t0 6\r\nli $t1 7\r\nmul $t2 $t0 $t1")
    assert reg(c, "$t2") == 42

def test_mult_hi_lo():
    c = run("li $t0 10\r\nli $t1 5\r\nmult $t0 $t1\r\nmflo $t2\r\nmfhi $t3") 
    assert reg(c, "$t2") == 50
    assert reg(c, "$t3") == 0

    c = run("li $t0 -1\r\nli $t1 2\r\nmult $t0 $t1") 
    assert reg(c, "$lo") == -2
    assert reg(c, "$hi") == -1 


def test_validate_username():
    assert validate_username("abc123")[0] == True
    assert validate_username("a" * 20)[0] == True #exactly the max length
    assert validate_username("a" * 21)[0] == False #one over the max
    assert validate_username("bad user")[0] == False #space
    assert validate_username("bad!")[0] == False #symbol
    assert validate_username("")[0] == False #empty

def test_validate_password():
    assert validate_password("abcd")[0] == True #exactly the min length
    assert validate_password("abc")[0] == False #one under the min
    assert validate_password("has space")[0] == False


def test_main_page_bad_file_id(offline_client):
    response = offline_client.get('/?file_id=abc') #file id that isn't a number shouldn't crash
    assert response.status_code == 200

def test_run_code(offline_client):
    response = offline_client.post('/', data={'mips_code': 'li $t0 1234567'})
    assert response.status_code == 200
    assert b"<td>1234567</td>" in response.data #register value shows in the register panel

def test_run_bad_code(offline_client):
    response = offline_client.post('/', data={'mips_code': 'add $t0 $t1'})
    assert response.status_code == 200 
    assert b"expects 3 arguments, received 2" in response.data 