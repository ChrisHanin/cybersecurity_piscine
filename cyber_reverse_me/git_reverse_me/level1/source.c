#include <stdio.h>
#include <string.h>

// __stack_check

int main(void) {
    char secret_key[] = "__stack_check";
    char user_input[100];

    printf("Please enter key: ");
    scanf("%s", user_input);

    if (strcmp(user_input, secret_key) == 0) {
        printf("Good job.\n");
    } else {
        printf("Nope.\n");
    }

    return 0;
}