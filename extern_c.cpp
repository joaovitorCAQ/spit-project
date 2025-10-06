#include <iostream>
using namespace std;

extern "C" {

    // soma1 - DV1
    int soma1(int tamanho[11]) {
        int soma = 0;
        for (int i = 0, peso = 10; i < 9; i++, peso--) {
            soma += tamanho[i] * peso;
        }
        return soma;
    }

    // soma2 - DV2
    int soma2(int tamanho[11]) {
        int soma = 0;
        for (int i = 0, peso = 11; i < 10; i++, peso--) {
            soma += tamanho[i] * peso;
        }
        return soma;
    }

    int listar(int tamanho[11], int tipo_soma) {
        int lis = 0;
        if (tipo_soma == 1)
            lis = soma1(tamanho);
        else
            lis = soma2(tamanho);
        return lis;
    }

    // calcular DV1 e DV2
    void calculo(int tamanho[11], int* dv1, int* dv2) {
        int res1 = soma1(tamanho) % 11;
        *dv1 = (res1 < 2) ? 0 : 11 - res1;
        tamanho[9] = *dv1;

        int res2 = soma2(tamanho) % 11;
        *dv2 = (res2 < 2) ? 0 : 11 - res2;
        tamanho[10] = *dv2;
    }

    void print_cpf(int tamanho[11]) {
        for (int i = 0; i < 11; i++) {
            cout << tamanho[i];
        }
        cout << endl;
    }

}
