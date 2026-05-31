package com.leximap.app.ui.components

import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import com.leximap.app.ui.theme.ButtonFill
import com.leximap.app.ui.theme.ButtonShape
import com.leximap.app.ui.theme.ButtonText

@Composable
fun NeuButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    content: @Composable () -> Unit,
) {
    Button(
        onClick = onClick,
        modifier = modifier,
        colors = ButtonDefaults.buttonColors(containerColor = ButtonFill, contentColor = ButtonText),
        shape = ButtonShape,
    ) {
        content()
    }
}
