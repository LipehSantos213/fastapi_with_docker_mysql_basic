from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.banco import ENGINE, get_db
from app.models import Usuario

chave = "ChaveSecretamenteSecreta"
algoritomo = "HS256"
token_expira_em_minitos = 30

pwd_context = CryptContext(schemes=["bcrypt_sha256"], deprecated="auto")
oAuthscheme = OAuth2PasswordBearer(tokenUrl="login")

def criar_token(dado:dict,expire_delta:timedelta = None ):
    dado_copia = dado.copy()
    expira = datetime.utcnow()+(expire_delta or timedelta(minutes=15))
    dado_copia.update({"exp":expira.timestamp()})
    return jwt.encode(dado_copia, chave, algorithm=algoritomo)


async def obter_usuario_pelo_token(token:str, db:Session):
    try:
        payload = jwt.decode(token, chave, algorithms=algoritomo)
        email = payload.get("sub")
        if email is None:
            raise HTTPException(401, detail="Token Invalido !!!")
    except JWTError:
        raise HTTPException(401, detail="Token Invalido !!!")
    user = db.query(Usuario).filter(Usuario.email == email).first()
    if not user:
        raise HTTPException(401, detail="Usuario não encontrado !!!")
    return user


def gerar_hash_dado(dado):
    return pwd_context.hash(dado)
def verificar_hash_dado(dado:str,dado_hash:str):
    # compara o dado digitado com oq tem no banco
    return pwd_context.verify(dado, dado_hash)