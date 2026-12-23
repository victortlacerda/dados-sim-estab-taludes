# Bishop simplificado com busca exaustiva (verificação da busca do Slide)

Programa próprio em C, independente do Slide, para o talude homogêneo do banco (mesma geometria e mesmo
nível d'água de `geo/geometria.py`; γ acima e γsat abaixo do NA; γw = 9,81 kN/m³; 50 fatias).
Testa 55 mil círculos por talude (saída, entrada e flecha) e refina os 8 melhores.
Uma superfície é descartada quando m_α < 0,2. Com trinca seca, o círculo termina na cota z abaixo da crista.

    gcc -O3 -march=native -o bishop bishop.c -lm
    ./bishop < entrada.txt      # id H beta c phi gamma gamma_sat hw(-1 = seco) z_trinca(0 = sem)

`bishop_exaustivo.csv`: um talude por linha (`id` igual ao de `tabela_casos.csv`). Nos taludes secos sem trinca
a diferença mediana para o Slide é de 0,4 %. Resultados na decisão D36 e no capítulo 07.
