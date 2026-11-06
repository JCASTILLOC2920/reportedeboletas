# -*- coding: utf-8 -*-
import sys
import os
import json
import sqlite3

sys.path.insert(0, r"e:\CUADERNOS COLAB")
from criptografo_qr_soberano import firmar_boleta, guardar_boleta_en_sqlite, verificar_boleta_contra_base_datos

print("=== TEST 1: GENERACIÓN DE FIRMA SOBERANA DE BOLETA ===")
boleta_sample = {
    "codigo": "BOL-2026-0001",
    "clienteId": 1,
    "razonSocial": "CLÍNICA LA LUZ S.A.C.",
    "ruc": "20517865270",
    "total": 70.0,
    "montos": [70.0],
    "numMuestras": 1,
    "fecha": "2026-10-30T13:30:00.000Z",
    "createdAt": "2026-10-30T13:30:00.000Z"
}

f = firmar_boleta(boleta_sample["codigo"], boleta_sample["ruc"], boleta_sample["fecha"], boleta_sample["total"])
assert f["valido"] is True, "Firma no valida"
assert len(f["firma_hex"]) == 32, f"Longitud firma invalida: {len(f['firma_hex'])}"
assert len(f["hash_completo"]) == 64, f"Longitud sha256 invalida: {len(f['hash_completo'])}"
print(f"   -> Código: {f['codigo']}")
print(f"   -> Mensaje Canónico: {f['mensaje_canonico']}")
print(f"   -> Hash Completo SHA-256: {f['hash_completo']}")
print(f"   -> Firma Truncada (32 hex): {f['firma_hex']}")

print("\n=== TEST 2: PERSISTENCIA EN SQLITE LOCAL ===")
ok_save = guardar_boleta_en_sqlite(boleta_sample)
assert ok_save is True, "Error guardando en SQLite"
print("   -> Boleta guardada exitosamente en boletas_database.sqlite")

print("\n=== TEST 3: VERIFICACIÓN POSITIVA (BOLETA AUTÉNTICA) ===")
res_ok = verificar_boleta_contra_base_datos("BOL-2026-0001", f["firma_hex"])
assert res_ok["autentico"] is True, "Deberia ser autentico"
assert "BOLETA AUTÉNTICA - REGISTRADA EN JC PATH LAB" in res_ok["mensaje"], "Mensaje incorrecto"
print(f"   -> Estado: {res_ok['estado']}")
print(f"   -> Dictamen: {res_ok['mensaje']}")
print(f"   -> Datos Oficiales: {res_ok['datos_oficiales']['razonSocial']} | Total: S/ {res_ok['datos_oficiales']['total']}")

print("\n=== TEST 4: VERIFICACIÓN NEGATIVA (FIRMA FALSA / ADULTERADA) ===")
res_fake = verificar_boleta_contra_base_datos("BOL-2026-0001", "badc0ffee00000000000000000000000")
assert res_fake["autentico"] is False, "Firma falsa no debe ser autentica"
assert res_fake["estado"] == "FIRMA_INVALIDA", "Estado incorrecto"
print(f"   -> Dictamen fraude detectado: {res_fake['mensaje']}")

print("\n=== TEST 5: VERIFICACIÓN NEGATIVA (BOLETA INEXISTENTE) ===")
res_none = verificar_boleta_contra_base_datos("BOL-9999-9999", f["firma_hex"])
assert res_none["autentico"] is False, "Boleta inexistente no debe ser autentica"
assert res_none["estado"] == "NO_REGISTRADO", "Estado incorrecto"
print(f"   -> Dictamen boleta inexistente: {res_none['mensaje']}")

print("\n=== TEST 6: VERIFICACIÓN DE ARCHIVOS INTEGRADOS ===")
rep_dir = r"C:\Users\HP\Desktop\repositorio\reportedeboletas"
assert os.path.exists(os.path.join(rep_dir, "qrcode.min.js")), "qrcode.min.js no existe"
assert os.path.exists(os.path.join(rep_dir, "verificar_boleta.html")), "verificar_boleta.html no existe"
with open(os.path.join(rep_dir, "index.html"), "r", encoding="utf-8") as fi:
    idx = fi.read()
    assert "qrcode.min.js" in idx, "qrcode.min.js no referenciado en index.html"
    assert "VALIDACIÓN ZERO-TRUST ANTIFRAUDE" in idx, "Falta distintivo en index.html"
    assert "modal-qr-container" in idx, "Falta modal en index.html"

with open(os.path.join(rep_dir, "antigravity.js"), "r", encoding="utf-8") as fj:
    js_content = fj.read()
    assert "SOBERANA_SECRET_KEY" in js_content, "Falta SOBERANA_SECRET_KEY en antigravity.js"
    assert "generarSelloCriptograficoBoleta" in js_content, "Falta generarSelloCriptograficoBoleta en antigravity.js"
    assert "generarQRCodeDataURL" in js_content, "Falta generarQRCodeDataURL en antigravity.js"
    assert "verQRBoleta" in js_content, "Falta verQRBoleta en antigravity.js"
    assert "VALIDACIÓN ZERO-TRUST ANTIFRAUDE" in js_content, "Falta titulo en PDF"
    assert "Escanee para certificar la autenticidad fiscal y legal del comprobante. JC PATH LAB." in js_content, "Falta subtexto en PDF"

print("   -> qrcode.min.js: OK")
print("   -> verificar_boleta.html: OK")
print("   -> index.html Zero-Trust UI & Modal: OK")
print("   -> antigravity.js Criptografía & PDF QR: OK")
print("\n[OK] TODOS LOS TESTS UNITARIOS PASARON AL 100% CON EXITO.")
