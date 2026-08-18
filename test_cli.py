import test as quiz_app


def test_cargar_preguntas_filtra_filas_invalidas(tmp_path):
    csv_path = tmp_path / "preguntas.csv"
    csv_path.write_text(
        "question,correct_answer,option_a,option_b,option_c,option_d\n"
        "Pregunta valida,a,Uno,Dos,Tres,Cuatro\n"
        ",b,Uno,Dos,Tres,Cuatro\n",
        encoding="utf-8",
    )

    preguntas = quiz_app.cargar_preguntas(str(csv_path))

    assert len(preguntas) == 1
    assert preguntas[0]["question"] == "Pregunta valida"
    assert preguntas[0]["correct_answer"] == "a"


def test_mostrar_pregunta_retorna_opciones(capsys):
    pregunta = {
        "question": "¿Capital de Argentina?",
        "option_a": "Mendoza",
        "option_b": "Buenos Aires",
        "correct_answer": "b",
    }

    opciones = quiz_app.mostrar_pregunta(pregunta, 1)

    salida = capsys.readouterr().out
    assert "Pregunta 1: ¿Capital de Argentina?" in salida
    assert opciones["a"] == "Mendoza"
    assert opciones["b"] == "Buenos Aires"
    assert opciones["c"] == ""
    assert opciones["d"] == ""
