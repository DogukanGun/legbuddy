package com.leximap.app.ui.screens.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.leximap.app.ui.components.NeuButton
import com.leximap.app.ui.theme.*

@Composable
fun LoginScreen(
    onLoginSuccess: () -> Unit,
    onGoToRegister: () -> Unit,
    viewModel: LoginViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var username by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }

    LaunchedEffect(state) {
        if (state is AuthUiState.Success) onLoginSuccess()
    }

    Box(
        Modifier
            .fillMaxSize()
            .background(Background),
        contentAlignment = Alignment.Center,
    ) {
        Column(
            Modifier
                .fillMaxWidth()
                .padding(32.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            Text("LEXIMAP", style = MaterialTheme.typography.displayMedium, color = OnSurface)
            Text("Legal Intelligence Platform", style = MaterialTheme.typography.labelLarge, color = Secondary)

            Spacer(Modifier.height(16.dp))

            AuthTextField(
                value = username,
                onValueChange = { username = it },
                label = "USERNAME",
            )
            AuthTextField(
                value = password,
                onValueChange = { password = it },
                label = "PASSWORD",
                isPassword = true,
            )

            (state as? AuthUiState.Error)?.let {
                Text(it.message, color = Error, style = MaterialTheme.typography.bodySmall)
            }

            NeuButton(
                onClick = { viewModel.login(username, password) },
                modifier = Modifier.fillMaxWidth(),
            ) {
                if (state is AuthUiState.Loading) {
                    CircularProgressIndicator(color = OnSecondary, modifier = Modifier.size(20.dp), strokeWidth = 2.dp)
                } else {
                    Text("SIGN IN", style = MaterialTheme.typography.labelSmall, color = OnSecondary)
                }
            }

            TextButton(onClick = onGoToRegister) {
                Text("Don't have an account? Register", color = Secondary, style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}

@Composable
fun AuthTextField(
    value: String,
    onValueChange: (String) -> Unit,
    label: String,
    isPassword: Boolean = false,
) {
    OutlinedTextField(
        value = value,
        onValueChange = onValueChange,
        modifier = Modifier.fillMaxWidth(),
        label = { Text(label, style = MaterialTheme.typography.labelSmall) },
        visualTransformation = if (isPassword) PasswordVisualTransformation() else androidx.compose.ui.text.input.VisualTransformation.None,
        keyboardOptions = if (isPassword) KeyboardOptions(keyboardType = KeyboardType.Password) else KeyboardOptions.Default,
        colors = OutlinedTextFieldDefaults.colors(
            focusedBorderColor   = Secondary,
            unfocusedBorderColor = OutlineVariant,
            focusedLabelColor    = Secondary,
            unfocusedLabelColor  = OnSurfaceVariant,
            cursorColor          = Secondary,
            focusedTextColor     = OnSurface,
            unfocusedTextColor   = OnSurface,
        ),
        shape = RoundedCornerShape(0.dp),
        singleLine = true,
    )
}
