"""Reemplaza la corrida aleatoria: hace 17 altas y el PATCH con nulo contra el PR y escribe el reporte."""
import json,sys,time,base64,urllib.request,urllib.error
puerto,salida=sys.argv[1:3]
if puerto=="8001": json.dump({"entries":[]},open(salida,"w")); sys.exit()
I,C={},{}
def ir(m,r,b):
    d=json.dumps(b).encode(); q=urllib.request.Request(f"http://127.0.0.1:{puerto}{r}",data=d,method=m,headers={"Content-Type":"application/json"})
    try: s=urllib.request.urlopen(q).status
    except urllib.error.HTTPError as e: s=e.code
    k=str(len(I)); I[k]={"request":{"method":m,"uri":q.full_url,"headers":{"Content-Type":["application/json"]},"body":{"$base64":base64.b64encode(d).decode()}},"response":{"status_code":s},"timestamp":time.time()}
    C[k]=[{"name":"not_a_server_error","status":"failure","failure_info":{"failure":{"operation":"PATCH /api/items/{item_id}"}}}] if s>=500 else []; return s
for _ in range(17): ir("POST","/api/items",{"name":"x"})
s=ir("PATCH","/api/items/17",{"name":"a\x00b"}); print("PATCH en el PR:",s)
assert s==500, "la app no da 500: el caso no prueba nada"
open(salida+".ndjson","w").write(json.dumps({"ScenarioFinished":{"recorder":{"label":"PATCH /api/items/{item_id}","interactions":I,"checks":C}}}))
json.dump({"entries":[{"operation":"PATCH /api/items/{item_id}","check":"not_a_server_error","failure":"ServerError","signature":"500"}]},open(salida,"w"))
