# pip install fastapi uvicorn[standard]
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from httpcore import request
import oracledb
from pydantic import BaseModel

app = FastAPI()

@app.get("/")
def root():
    return {"message": "Hola"}

# python -m uvicorn main:app --reload

# dsn 
ORA_USER = "SYSTEM"
ORA_PASSWORD = "2590"
ORA_DSN = "localhost:1522/FREE"

# MODELOS PYDANTIC
class Reserva(BaseModel):
    id: int
    pasajero_id: int
    vuelo_id: int

class ReservaCrear(BaseModel):
    pasajero_id: int
    vuelo_id: int

class Vuelo(BaseModel):
    id: int
    codigo: int
    origen: str
    destino: str

# endpoints
# todas las reservas
@app.get("/reservas", response_model=list[Reserva])
def get_reservas():
    sql = "SELECT ID, PASAJERO_ID, VUELO_ID FROM RESERVA"
    try: 
        with oracledb.connect(user = ORA_USER, password= ORA_PASSWORD, dsn= ORA_DSN) as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()
                reservas = [Reserva(id=row[0], pasajero_id=row[1], vuelo_id=row[2]) for row in rows]
                return reservas
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/vuelos", response_model=list[Vuelo])
def get_vuelos():
    sql = "SELECT ID, CODIGO, ORIGEN, DESTINO FROM VUELO"
    try: 
        with oracledb.connect(user = ORA_USER, password= ORA_PASSWORD, dsn= ORA_DSN) as conn:
            with conn.cursor() as cur:
                cur.execute(sql)
                rows = cur.fetchall()
                vuelos = [Vuelo(id=row[0], codigo=row[1], origen=row[2], destino=row[3]) for row in rows]
                return vuelos
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/reservas", response_model=ReservaCrear)
async def create_reserva(reserva: ReservaCrear, request: Request):
    body = await request.json()
    pasajero_id = body.get("pasajero_id")
    vuelo_id = body.get("vuelo_id")

    if not pasajero_id or not vuelo_id:
        raise HTTPException(status_code=400, detail="Faltan datos obligatorios")
    
    sql = "INSERT INTO RESERVA (PASAJERO_ID, VUELO_ID) VALUES (:pasajero_id, :vuelo_id)"
    try:
        with oracledb.connect(user = ORA_USER, password= ORA_PASSWORD, dsn= ORA_DSN) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, pasajero_id=pasajero_id, vuelo_id=vuelo_id)
                conn.commit()
                reserva.pasajero_id = pasajero_id
                reserva.vuelo_id = vuelo_id
                return JSONResponse(content={"message": "Reserva creada exitosamente", "id_pasajero": reserva.pasajero_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    """
    sql = "INSERT INTO RESERVA (ID, PASAJERO_ID, VUELO_ID) VALUES (:id, :pasajero_id, :vuelo_id)"
    try: 
        with oracledb.connect(user = ORA_USER, password= ORA_PASSWORD, dsn= ORA_DSN) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, id=reserva.id, pasajero_id=reserva.pasajero_id, vuelo_id=reserva.vuelo_id)
                conn.commit()
                return reserva
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
        """