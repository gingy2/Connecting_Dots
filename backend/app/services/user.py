# scheme(user.py) / crud -> serivce -> router(contoller) -> front
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import User
from app.db.scheme.users import UserCreate, UserUpdate, UserLogin
from sqlalchemy.future import select
from app.db.crud import UserCrud
from fastapi import HTTPException
from app.core.jwt_handle import (
    get_password_hash, verify_password, create_refresh_token, create_access_token
)

# CRUD는 UserCrud에서 처리하고, Service에서는 비즈니스 규칙(유효성 검사, 비밀번호 해시, 예외처리 등)을 추가
class UserService:

    @staticmethod
    async def get_user(db:AsyncSession, user_id:int)-> User:
        db_user=await UserCrud.get_by_id(db, user_id)
        if not db_user:
            raise HTTPException(status_code=404, detail='user not found')
        return db_user

    @staticmethod
    async def signup(db:AsyncSession, user:UserCreate):
        #중복 username확인
        if await UserCrud.get_by_username(db, user.username):
            raise HTTPException(status_code=400,  detail="이미 사용중인 이름")
        
        #username없으면 -> username, password, email을 디비에 저장해야함
        hash_pw=get_password_hash(user.password) 
        user_create=UserCreate(username=user.username, password=hash_pw, email=user.email)

        try:
            db_user=await UserCrud.create(db,user_create)
            await db.commit()
            await db.refresh(db_user)
            return db_user
        
        except Exception:
            await db.rollback()
            raise HTTPException(status_code=401, detail="잘못된 이메일 또는 비번")


    @staticmethod
    async def login(db:AsyncSession, user:UserLogin):
        # get_email 함수 호출
        db_user=await UserCrud.get_by_email(db, user.email)

        # DB에 들어있는 암호화된 비번과 내가 입력한 비번 확인
        if not db_user or not verify_password(user.password, db_user.password):
            raise HTTPException(status_code=401, detail="잘못된 이메일 또는 비번")
        
        refresh_token=create_refresh_token(db_user.user_id)
        access_token=create_access_token(db_user.user_id)

        # DB에 리프레시 토큰 저장
        updated_user=await UserCrud.update_refresh_token_by_id(db, db_user.user_id, refresh_token)
        await db.commit()
        await db.refresh(updated_user)

        return updated_user, access_token, refresh_token
    
# 1. 이메일+비번-> 인증
# 2. jwt 액세스/리프레시 토큰 발급
# 3. 리프레시 토큰 DB 저장
# 4. DB 커밋 후 사용자 객체 최신화
# 5. 사용자 정보+jwt 액세스/리프레시 토큰 반환