from app.db.db import init_db

if __name__ == "__main__":
    init_db("schema.sql")
    print("数据库初始化完成")
