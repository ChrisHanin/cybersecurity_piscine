#include <stdio.h>
#include <string.h>
#include <stdlib.h>

// 42042042042042042042042

void ok() {
    puts("Good job.");
}

void no() {
    puts("Nope.");
    exit(1);
}

int main(void) {
    char input[64];
    char final_word[9];
    char temp[4];
    int scanf_result;
    long i;
    int j;

    printf("Please enter key: ");
    scanf_result = scanf("%s", input);

    if (scanf_result != 1) no();

    if (input[1] != '2') no();
    if (input[0] != '4') no();

    fflush(stdout);

    memset(final_word, 0, 9);
    final_word[0] = '*';   // 0x2a

    i = 2;
    j = 1;

    while ((strlen(final_word) < 8) || (i < (long)strlen(input))) {
        temp[0] = input[i];
        temp[1] = input[i + 1];
        temp[2] = input[i + 2];
        temp[3] = '\0';

        final_word[j] = (char)atoi(temp);

        i += 3;
        j += 1;
    }

    final_word[j] = '\0';

    switch (strcmp(final_word, "********")) {
        case  0:  ok(); break;
        default:  no(); break;
    }

    return 0;