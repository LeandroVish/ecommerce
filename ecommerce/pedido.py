from ecommerce.item_pedido import ItemPedido
from ecommerce.pagamento import Pagamento
from ecommerce.status_pedido import StatusPedido
from ecommerce.estrategia_desconto import EstrategiaDesconto
from ecommerce.cupom import Cupom


class DescontoProgressivo(EstrategiaDesconto):

    def __init__(self, quantidade_itens: int) -> None:
        self._quantidade_itens = quantidade_itens

    def calcular(self, total: float) -> float:
        if self._quantidade_itens >= 10:
            return total * 0.80
        if self._quantidade_itens >= 5:
            return total * 0.90
        return total

class Pedido:

    def __init__(self) -> None:
        self._itens: list[ItemPedido] = []
        self._status = StatusPedido.CRIADO
        self._pagamento: Pagamento | None = None
        self._cupom: Cupom | None = None

    @property
    def cupom(self) -> Cupom | None:
        return self._cupom

    @property
    def pagamento(self) -> Pagamento | None:
        return self._pagamento

    @property
    def itens(self) -> list[ItemPedido]:
        return list(self._itens)

    @property
    def status(self) -> str:
        return self._status

    def aplicar_cupom(self, cupom: Cupom) -> None:
        if not cupom.esta_valido():
            raise ValueError(f"Cupom {cupom.codigo} esta expirado")
        self._cupom = cupom

    def adicionar_item(self, produto: "Produto", quantidade: int) -> None:
        if self._status != StatusPedido.CRIADO:
            raise ValueError("Não é possível adicionar itens a um pedido já finalizado")
        preco_no_momento = produto.preco
        self._itens.append(ItemPedido(produto, quantidade, preco_no_momento))

    def calcular_total(self, estrategia_desconto: EstrategiaDesconto | None = None) -> float:
            total = sum(item.calcular_subtotal() for item in self._itens)
            if self._cupom is not None:
                return self._cupom.calcular_desconto(total)
            if estrategia_desconto is None:
                return total
            return estrategia_desconto.calcular(total)

    def calcular_total(self) -> float:
        return sum(item.calcular_subtotal() for item in self._itens)
        


    def calcular_total_com_desconto(self, tipo_cliente: str) -> float:
        total = self.calcular_total()
        if tipo_cliente == "vip":
            total -= total * 0.15
        elif tipo_cliente == "frequente":
            total -= total * 0.10
        elif tipo_cliente == "aniversario":
            total -= total * 0.20
        return total

    def quantidade_itens(self) -> int:
        return len(self._itens)

    def _transicionar(self, novo_status: str) -> None:
        if not StatusPedido.transicao_valida(self._status, novo_status):
            raise ValueError(
                f"Transicao invalida: {self._status} -> {novo_status}"
            )
        self._status = novo_status

    def pagar(self) -> None:
        self._transicionar(StatusPedido.PAGO)
        self._pagamento = Pagamento(self, self.calcular_total())

    def enviar(self) -> None:
        self._transicionar(StatusPedido.ENVIADO)

    def entregar(self) -> None:
        self._transicionar(StatusPedido.ENTREGUE)

    def cancelar(self) -> None:
        self._transicionar(StatusPedido.CANCELADO)