from datetime import datetime, timedelta, timezone
from typing import Annotated # Для добавления дополнительных метаданных к подсказкам типов

import jwt
from fastapi import Depends, FastAPI, HTTPException, status # Импортирует различные компоненты, связанные с работой с зависимостями, созданием приложения, обработкой ошибок и указанием статусных кодов.
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm # Для реализации аутентификации по паролю
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash # Для обработки хэшей паролей
from pydantic import BaseModel, field_validator, EmailStr  # Для определения моделей данных и правил их проверки.
from sqlalchemy.ext.asyncio import AsyncSession

from sqlmodel import select  # ДЛя работы с БД

from dependencies.db import get_db_session

SECRET_KEY = "109b49727eb4d7ec545bf30fd7ba9950a6c86638f396745bc5718195a0bebdfb"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

from models.users import User


class Token(BaseModel): # Модель данных для запросов\ответов
    access_token: str
    token_type: str

class TokenData(BaseModel): # Модель данных, хранящая имя пользователя
    username: str | None = None


class UserRegisterRequest(BaseModel): # Модель данных для регистрации
    login: str
    email: EmailStr
    password: str
    password_confirm: str
    nickname: str

    @field_validator('login')
    def validate_login(self, string):
        if len(string) == 0:
            raise ValueError('Логин не должен быть пустым!')
        return string

    @field_validator('nickname')
    def validate_nickname(self, string):
        if len(string) == 0:
            raise ValueError('Никнейм не должен быть пустым!')
        return string

    @field_validator('password')
    def validate_password(self, string):
        if len(string) < 5:
            raise ValueError('Пароль должен быть более 5 символов!')
        return string

    @field_validator('password_confirm')
    def passwords_match(self,string, info):
        if 'password' in info.data and string != info.data['password']:
            raise ValueError('Пароли не совпадают!')
        return string

class UserRegisterResponse(BaseModel):
    id: int
    login: str
    email: str
    nickname: str
    role: str
    created_at: datetime


class UserResponse(BaseModel): # Модель данных существующего пользователя
    id: int
    login: str
    email: str
    role: str
    nickname: str
    created_at: datetime

class UserInDB(UserResponse):
    hashed_password: str

password_hash = PasswordHash.recommended() # Инициализация хэша с рекомендованными настройками
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token") # Схема для получения токена из запроса
app = FastAPI()

def verify_password(plain_password, hashed_password):
    return password_hash.verify(plain_password, hashed_password)

def get_password_hash(password):
    return password_hash.hash(password)

async def get_user(session: AsyncSession, username: str):
    statement = select(User).where(User.login == username)
    result = await session.execute(statement)
    user = result.first()  # Это возвращает кортеж или None
    if user:
        user_obj = user[0]  # Нужно извлечь объект из кортежа
        return UserInDB(
            id=user_obj.id,  # Добавить id
            login=user_obj.login,
            email=user_obj.email,
            role=user_obj.role,
            nickname=user_obj.nickname,
            created_at=user_obj.created_at,
            hashed_password=user_obj.password_hash
        )
    return None

async def authenticate_user(session: AsyncSession, username: str, password: str):
    user = await get_user(session, username)
    if not user or not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None): # Функция для работы с JWT токенами. Передаем данные и время жизни токена
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire}) # Обновляем время истечения
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)],  # Depends(oauth2_scheme) - ищет заголовок Authorization: Bearer <токен>; извлекает токен из заголовка, если такого нет, то 401
                           session: AsyncSession = Depends(get_db_session)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub") # Получаем Subject
        if username is None:
            raise credentials_exception
        token_data = TokenData(username = username)
    except InvalidTokenError:
        raise credentials_exception
    user = await get_user(session, username = token_data.username)
    if user is None:
        raise credentials_exception
    return user


@app.post("/register", response_model=UserRegisterResponse)
async def register_user(user_data: UserRegisterRequest,
        session: AsyncSession = Depends(get_db_session)):
    existing_user = await session.execute(select(User).where((User.login == user_data.login) | (User.email == user_data.email))) # Проверим есть ли уже логин или email
    if existing_user.first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким логином или email уже существует."
        )
    new_user = User(# Создание пользователя
        login=user_data.login,
        email=user_data.email,
        password_hash=get_password_hash(user_data.password),
        nickname=user_data.nickname,
        role="user"
    )
    session.add(new_user) # Добавляем объект в сессию, пока не записываем в БД
    await session.commit() # Фиксируем изменения
    await session.refresh(new_user) # Загружаем данные
    return UserRegisterResponse(
        id=new_user.id,
        login=new_user.login,
        email=new_user.email,
        nickname=new_user.nickname,
        role=new_user.role,
        created_at=new_user.created_at
)

@app.post("/token")
async def login_for_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: AsyncSession = Depends(get_db_session),
) -> Token:
    user = await authenticate_user(session, form_data.username, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.login}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


@app.get("/users/me/", response_model=UserResponse)
async def read_users_me(
    current_user: Annotated[UserInDB, Depends(get_current_user)],
):
    return current_user


@app.get("/users/me/items/") # Тест
async def read_own_items(
    current_user: Annotated[UserInDB, Depends(get_current_user)],
):
    return [{"item_id": "Foo", "owner": current_user.login}]