from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session
from app.auth import obter_usuario_pelo_token, oAuthscheme
from app.banco import get_db, BASE, ENGINE
from app.crud import criar_usuario, buscar_usuario_pelo_id, pegar_post_especifico, remover_post_do_usuario, remover_todos_os_posts, remover_usuario, atualizar_nome_usuario, criar_post_para_usuario, buscar_post_do_usuario, atualizar_post_do_user, autenticar_usuario
from app.models import PostBase, Token, Usuario, Post, UsuarioBase, UsuarioLogin

from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

app.add_middleware( # CORS
    CORSMiddleware,
    allow_origins=["*"],  # libera tudo só para desenvolvimento
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE.metadata.create_all(bind=ENGINE)

@app.post("/sign-up")
def rota_create_user(user: UsuarioBase, db:Session = Depends(get_db)):
    return criar_usuario(user, db)

@app.post("/login", response_model=Token)
def rota_login(usuario:UsuarioLogin, db:Session = Depends(get_db)):
    # RETORNA UM TOKEN PARA O USUARIO
    return autenticar_usuario(usuario.email, usuario.senha,db)

@app.get("/user/perfil")
async def rota_ver_meu_perfil(token:str = Depends(oAuthscheme), db:Session=Depends(get_db)):
    usuario = await obter_usuario_pelo_token(token, db)
    return {"nome":usuario.nome, "email":usuario.email}                      

@app.post("/user/criar-posts")
async def rota_criar_post(post:PostBase, token:str = Depends(oAuthscheme), db:Session=Depends(get_db)):
    return await criar_post_para_usuario(token, post, db)

@app.get("/user/pegar-posts-especifico/{posicao}")
async def rota_pegar_um_post_do_usuario(posicao:int,token:str = Depends(oAuthscheme),  db:Session = Depends(get_db)):
    return await pegar_post_especifico(token, posicao, db)

@app.get("/user/pegar-posts")
async def rota_pegar_posts_do_user(token:str = Depends(oAuthscheme),db:Session = Depends(get_db)):
    return await buscar_post_do_usuario(token,db)

@app.put("/user/atualizar-posts/{posicao}")
async def rota_atualizar_post_do_usuario(post:PostBase,posicao:int, token:str = Depends(oAuthscheme), db:Session=Depends(get_db)):
    return await atualizar_post_do_user(token, posicao, post, db)

@app.delete("/user/deletar-posts/{posicao}")
async def rota_deletar_post_do_usuario(posicao:int, token:str = Depends(oAuthscheme),  db:Session = Depends(get_db)):
    return await remover_post_do_usuario(token,posicao, db)

@app.delete("/user/deletar-todos-posts")
async def rota_deletar_todos_os_posts(token:str = Depends(oAuthscheme), db:Session=Depends(get_db)):
    return await remover_todos_os_posts(token, db)


@app.get("/admin/user/{id_user}")
async def rota_pegar_usuario_pelo_id(id_user:int, token:str = Depends(oAuthscheme), db:Session = Depends(get_db)):
    return await buscar_usuario_pelo_id(id_user,token,db)

@app.put("/admin/atualizar-user/{id_user}")
async def rota_atualizar_usuario(id_user:int, nome_novo:str, token:str = Depends(oAuthscheme),db:Session = Depends(get_db)):
    return await atualizar_nome_usuario(id_user=id_user, nome_novo=nome_novo,token=token, db=db) # ADMIN

@app.delete("/admin/deletar-user/{id_user}")
async def rota_deletar_usuario(id_user:int,token:str = Depends(oAuthscheme), db:Session = Depends(get_db)):
    return await remover_usuario(id_user=id_user,token=token, db=db) # ADMIN

@app.get("/")
def rota_raiz():
    return {"menssagem":"Api rodando !!!"}