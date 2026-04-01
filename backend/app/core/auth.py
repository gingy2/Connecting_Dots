from fastapi import Request, Response, HTTPException
from jwt import ExpiredSignatureError, InvalidTokenError
from app.core.settings import settings
from app.core.jwt_handle import verify_token
from typing import Optional

# JWT 토큰을 쿠키로 설정 (-> 클라이언트(유저)pc에 저장됨)
# httponly=True : 쿠키를 만들면 js에서 접근 불가(xss공격방어)
# samesite='Lax' : 외부 도메인 요청 시 쿠키 전송 제한됨
def set_auth_cookies(response:Response, access_token:str, refresh_token:str)->None:
    
    response.set_cookie(
        key='access_token',
        value=access_token,
        max_age=int(settings.access_token_expire_seconds),
        secure=False,
        httponly=True,
        samesite='Lax',
    )
    
    response.set_cookie(
        key='refresh_token',
        value=refresh_token,
        max_age=int(settings.refresh_token_expire_seconds),
        secure=False,
        httponly=True,
        samesite='Lax',
    )

# 사용자 쿠키에 엑세스 토큰 있는지 확인 (없으면 예외 발생)
# 쿠키에서 가져온 엑세스 토큰 검증(유효 여부)-> 인증 로직
async def get_user_id(request:Request)->int:
    access_token=request.cookies.get('access_token')
    if not access_token:
        raise HTTPException(status_code=401, detail='access token missing')
    
    # 토큰에서 사용자id를 추출 -> 정상 토큰이면 사용자id 반환
    try:
        user_id=verify_token(access_token)
        if user_id is None:
            raise HTTPException(status_code=401, detail='no uid')
        return user_id
    except ExpiredSignatureError:
        raise HTTPException(status_code=401, detail='access token expired')
    except InvalidTokenError:
        raise HTTPException(status_code=401, detail='invalid access token')

# 토큰이 없거나 유효하지 않아도 오류 발생X 그냥 None 반환함
async def get_optional(request:Request)-> Optional[int]:
    access_token=request.cookies.get('access_token')
    if not access_token:
        return None
    try:
        return verify_token(access_token)
    except (ExpiredSignatureError, InvalidTokenError):
        return None