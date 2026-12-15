"""Executa a leitura de arquivos não confiáveis em processo separado, com limite de tempo.

Se o leitor de PDF ou a biblioteca nativa C2PA travarem ou caírem, só o processo filho morre.
A função precisa ser de nível de módulo e os argumentos e o retorno, serializáveis.
"""

from __future__ import annotations

import multiprocessing
import time
from typing import Any, Callable


class IsolatedError(Exception):
    def __init__(self, name: str, message: str) -> None:
        super().__init__(message)
        self.name = name


class IsolatedTimeout(IsolatedError):
    def __init__(self, seconds: float) -> None:
        super().__init__("Timeout", f"leitura excedeu {seconds:g} s e foi interrompida")


def _child(pipe, function: Callable, args: tuple) -> None:
    try:
        pipe.send((True, function(*args)))
    except BaseException as error:  # o erro volta ao processo principal como dado
        pipe.send((False, (type(error).__name__, str(error)[:300])))


def run_isolated(function: Callable, args: tuple, timeout: float) -> Any:
    context = multiprocessing.get_context("spawn")
    receiver, sender = context.Pipe(duplex=False)
    process = context.Process(target=_child, args=(sender, function, args), daemon=True)
    process.start()
    sender.close()
    try:
        # No Windows o filho que morre antes de receber o canal não fecha a ponta do pai:
        # é preciso olhar também se o processo ainda vive, senão só o limite de tempo avisa.
        deadline = time.monotonic() + timeout
        while not receiver.poll(0.05):
            if not process.is_alive() and not receiver.poll(0):
                raise IsolatedError("Crash", "o processo de leitura encerrou sem responder")
            if time.monotonic() > deadline:
                raise IsolatedTimeout(timeout)
        try:
            succeeded, value = receiver.recv()
        except EOFError:
            raise IsolatedError("Crash", "o processo de leitura encerrou sem responder") from None
    finally:
        if process.is_alive():
            process.kill()
        process.join(5)
        receiver.close()
    if not succeeded:
        raise IsolatedError(*value)
    return value
