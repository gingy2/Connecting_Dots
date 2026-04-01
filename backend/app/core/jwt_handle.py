from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
import jwt
from app.core.settings import settings
import uuid

# 해싱 방식과 정책 관리 (by using 'bcrypt'algorythm-> 입력된 비번 암호화)
pwd_crypt=CryptContext(schemes=['bcrypt'])

def get_password_hash(password:str):
    trunc_password=password.encode('utf-8')[:72]
    return pwd_crypt.hash(trunc_password)

# 평문 비번과 해시값 비교해서 같으면 true
def verify_password(plain_pw:str, hashed_pw:str)->bool:
    trunc_password=plain_pw.encode('utf-8')[:72]
    return pwd_crypt.verify(trunc_password, hashed_pw)

def create_token(uid:int, expires_delta:timedelta, **kwargs)->str:
    to_encode=kwargs.copy()
    expire=datetime.now(timezone.utc)+timedelta(seconds=expires_delta)
    to_encode.update({'exp':expire, 'uid':uid})
    encoded_jwt=jwt.encode(to_encode, settings.secret_key, settings.jwt_algorithm)
    return encoded_jwt

# create_token 함수 호출해서 jwt 생성-> uid, exp 포함-> kwargs 없으면 payload는 uid, exp만 있음
def create_access_token(uid:int)->str:
    return create_token(uid=uid, expires_delta=settings.access_token_expire_seconds)

# 리프레시 토큰 관리 (재발급/로그아웃 시 무효화)
# jti (jwt id): 서버에서 토큰 재사용 방지 관리 기능 (대규모 프로젝트에 적합)
# uuid: 전세계에서 유일하게 식별할 수 있는 128비트값 생성. (1,4권장)
# uuid1()은 컴퓨터 네트워크 주소 기반으로 생성-> 보안 약할 수 있음
# uuid4() 랜덤 생성-> 보안 better
def create_refresh_token(uid:int):
    return create_token(uid=uid, jti=str(uuid.uuid4()), expires_delta=settings.refresh_token_expire_seconds)

# 토큰을 디코딩해서 payload를 딕셔너리로 반환
# 서명을 검증해서 토큰의 변조 여부 확인
def decode_token(token:str)->dict:
    return jwt.decode(
        token,
        settings.secret_key,
        algorithms=[settings.jwt_algorithm]
    )

# 토큰을 디코딩한 후 uid값을 꺼낸다-> 사용자 id
def verify_token(token:str)->int:
    payload=decode_token(token)
    return payload.get('uid')