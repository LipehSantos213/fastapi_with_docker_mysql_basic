
from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from app.banco import get_db
from app.models import Post, PostBase, Usuario, UsuarioBase
from app.auth import verificar_hash_dado, criar_token, obter_usuario_pelo_token
from app.auth import gerar_hash_dado


def autenticar_usuario(email:str, senha:str, db:Session):
    user = db.query(Usuario).filter(Usuario.email == email).first()
    if not user or not verificar_hash_dado(senha, user.senha):
        raise HTTPException(401, detail="Dados Invalidos !!!")
    token = criar_token({"sub":user.email})
    return {"access_token":token, "token_type":"bearer"}


def criar_usuario(user:UsuarioBase, db: Session):
    hash_senha = gerar_hash_dado(user.senha)
    novo_user = Usuario(
        nome=user.nome.strip(),
        email = user.email.strip(),
        senha=hash_senha
    )
    emailCadastrado = db.query(Usuario).filter(Usuario.email == user.email).first()
    if emailCadastrado:
        raise HTTPException(404, detail="Email ja cadastrado, tente outro")
    if not user.email.endswith("@gmail.com"):
        return {"mensagem":"Email invalido, digite novamente !!!"}
    db.add(novo_user) #adiciona o novo usuario na sesão
    db.commit() # salva as alterações
    db.refresh(novo_user)  # atualiza no banco
    return {
        "menssagem":"Usuario Cadastrado Com Sucesso !!!", 
        "dados":{
            "nome":novo_user.nome
            }
    }

async def buscar_usuario_pelo_id(id_user:int,token:str, db:Session):
    admin = await obter_usuario_pelo_token(token, db)
    if admin.email == "admin@gmail.com":# PRECISA SER MELHORADO
        usuario = db.query(Usuario).filter(Usuario.id == id_user).first()
        if not usuario:
            raise HTTPException(404, detail="Usuario não encontrado !!!")
        return {
            "menssagem":"Usuario Encontrado !",
            "dados":usuario
            }
    return {"menssagem":"Rota protegida, você precisa de autorização !"}


async def remover_usuario(id_user:int,token:str, db:Session):
    admin = await obter_usuario_pelo_token(token, db)
    if admin.email == "admin@gmail.com" and not admin.id == id_user: # PRECISA SER MELHORADO
        usuario = db.query(Usuario).filter(Usuario.id == id_user).first()
        if not usuario:
            raise HTTPException(404, detail="Usuario não encontrado !!!")
        db.delete(usuario)
        db.commit()
        return {"menssagem":"Usuario Deletado !!!", "dados":usuario}
    return {"menssagem":"Você precisa de autorização ou Não pode remover o Admin"}

async def atualizar_nome_usuario(id_user:int,nome_novo:str,token:str, db:Session):
    admin = await obter_usuario_pelo_token(token, db)
    if admin.email == "admin@gmail.com": # PRECISA SER MELHORADO
        usuario = db.query(Usuario).filter(Usuario.id == id_user).first()
        usuario.nome = nome_novo.strip()
        db.add(usuario)
        db.commit()
        db.refresh(usuario)
        return {
            "menssagem":"Usuário Atualizado !",
            "dados":usuario,
        }
    return {"menssagem":"Rota protegida, você precisa de autorização !"}    

async def criar_post_para_usuario(token: str, post:PostBase, db:Session):
    user = await obter_usuario_pelo_token(token, db)
    post_novo = Post(
        titulo=post.titulo.strip(),
        conteudo=post.conteudo.strip(),
        user_id = user.id
    )
    db.add(post_novo)
    db.commit()
    db.refresh(post_novo)
    return {"menssagem":"Post Criado com sucesso !!!"}

async def pegar_post_especifico(token:str, idPost:int, db:Session):
    user = await obter_usuario_pelo_token(token, db)
    posts = db.query(Post).filter(Post.user_id == user.id).order_by(Post.id.asc()).all()
    if not posts:
        raise HTTPException(404, detail="Usuario não tem nenhum Post")
    try:
        postUser = posts[idPost-1] # idPost == posicao
        return {"menssagem":"Post Buscado", "dados":{
            "nomeUser":user.nome,
            "post":postUser
        }}
    except (IndexError):
        raise HTTPException(404, detail=f"O Usuario não tem Post na Posição {idPost}")


async def buscar_post_do_usuario(token:str, db:Session):
    user = await obter_usuario_pelo_token(token,db)
    postUser = user.posts
    if not postUser:
        raise HTTPException(404, detail="Usuario não tem nenhum Post cadastrado !!!")
    postPublicUser = []
    for item in postUser:
        post = PostBase(titulo=item.titulo, conteudo=item.conteudo)
        postPublicUser.append(post)
    return {"menssagem":f"{len(postPublicUser)} Posts Buscados", "dados":postPublicUser}

async def atualizar_post_do_user(token:str, posicao:int, post:PostBase, db:Session):
    response = await pegar_post_especifico(token, posicao, db)
    postUser = response["dados"]["post"]
    postUser.titulo = post.titulo
    postUser.conteudo = post.conteudo
    db.add(postUser)
    db.commit()
    db.refresh(postUser)
    return {"menssagem":"Atualizado !!!", "dados":postUser}

async def remover_post_do_usuario(token:str, posicao:int, db:Session):
    response = await pegar_post_especifico(token,posicao,db)
    postUser = response["dados"]["post"]
    db.delete(postUser)
    db.commit()
    return {
        "menssagem":"Post Deletado !!!",
        "dados":{
            "titulo":postUser.titulo,
            "conteudo":postUser.conteudo
    }}

async def remover_todos_os_posts(token:str, db:Session):
    response = await buscar_post_do_usuario(token,db)
    listPostUser = response["dados"]
    try:
        for i in range(1, len(listPostUser)+1):
            remover_post_do_usuario(token,i,db)
        return {"menssagem": "Deletados !!!", "dados":listPostUser}
    except:
        raise HTTPException(404, detail="Error na execução do codigo !!!")
    
