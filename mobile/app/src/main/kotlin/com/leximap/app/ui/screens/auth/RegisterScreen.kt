package com.leximap.app.ui.screens.auth

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.leximap.app.ui.components.LexiTopBar
import com.leximap.app.ui.components.NeuButton
import com.leximap.app.ui.theme.*

@Composable
fun RegisterScreen(
    onRegisterSuccess: () -> Unit,
    onBack: () -> Unit,
    viewModel: RegisterViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    var email by remember { mutableStateOf("") }
    var username by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }

    LaunchedEffect(state) {
        if (state is AuthUiState.Success) onRegisterSuccess()
    }

    Column(Modifier.fillMaxSize().background(Background)) {
        LexiTopBar(title = "Create Account", onBack = onBack)
        HorizontalDivider(color = OutlineVariant, thickness = 1.dp)

        Column(
            Modifier
                .fillMaxWidth()
                .padding(32.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
        ) {
            AuthTextField(email, { email = it }, "EMAIL")
            AuthTextField(username, { username = it }, "USERNAME")
            AuthTextField(password, { password = it }, "PASSWORD", isPassword = true)

            (state as? AuthUiState.Error)?.let {
                Text(it.message, color = Error, style = MaterialTheme.typography.bodySmall)
            }

            NeuButton(
                onClick = { viewModel.register(email, password, username) },
                modifier = Modifier.fillMaxWidth(),
            ) {
                if (state is AuthUiState.Loading) {
                    CircularProgressIndicator(color = OnSecondary, modifier = Modifier.size(20.dp), strokeWidth = 2.dp)
                } else {
                    Text("CREATE ACCOUNT", style = MaterialTheme.typography.labelSmall, color = OnSecondary)
                }
            }
        }
    }
}
