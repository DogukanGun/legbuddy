package com.leximap.app.ui.navigation

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Scaffold
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.ui.Modifier
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import com.leximap.app.core.datastore.AuthTokenDataStore
import com.leximap.app.ui.screens.analysis.AnalysisScreen
import com.leximap.app.ui.screens.auth.LoginScreen
import com.leximap.app.ui.screens.auth.RegisterScreen
import com.leximap.app.ui.screens.chat.ChatScreen
import com.leximap.app.ui.screens.dashboard.DashboardScreen
import com.leximap.app.ui.screens.scan.ScanScreen
import com.leximap.app.ui.screens.vault.VaultScreen
import com.leximap.app.ui.theme.Background
import kotlinx.coroutines.flow.firstOrNull

@Composable
fun AppNavGraph(tokenDataStore: AuthTokenDataStore) {
    val navController = rememberNavController()
    val backStack = navController.currentBackStackEntryAsState()
    val currentRoute = backStack.value?.destination?.route

    val showBottomBar = currentRoute in listOf(Screen.Dashboard.route, Screen.Graph.route, Screen.Scan.route)
        || currentRoute?.startsWith("chat/") == true

    LaunchedEffect(Unit) {
        val token = tokenDataStore.tokenFlow.firstOrNull()
        if (token != null) {
            navController.navigate(Screen.Dashboard.route) {
                popUpTo(Screen.Login.route) { inclusive = true }
            }
        }
    }

    Scaffold(
        containerColor = Background,
        bottomBar = {
            if (showBottomBar) {
                BottomNavBar(currentRoute = currentRoute) { screen ->
                    val route = when (screen) {
                        Screen.Chat -> Screen.Chat.createRoute("default")
                        else        -> screen.route
                    }
                    navController.navigate(route) {
                        popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                        launchSingleTop = true
                        restoreState    = true
                    }
                }
            }
        },
    ) { innerPadding ->
        Box(
            modifier = Modifier
                .fillMaxSize()
                .background(Background)
                .padding(innerPadding),
        ) {
            NavHost(navController = navController, startDestination = Screen.Login.route) {

                composable(Screen.Login.route) {
                    LoginScreen(
                        onLoginSuccess  = {
                            navController.navigate(Screen.Dashboard.route) {
                                popUpTo(Screen.Login.route) { inclusive = true }
                            }
                        },
                        onGoToRegister  = { navController.navigate(Screen.Register.route) },
                    )
                }

                composable(Screen.Register.route) {
                    RegisterScreen(
                        onRegisterSuccess = {
                            navController.navigate(Screen.Login.route) {
                                popUpTo(Screen.Register.route) { inclusive = true }
                            }
                        },
                        onBack = { navController.popBackStack() },
                    )
                }

                composable(Screen.Dashboard.route) {
                    DashboardScreen(
                        onOpenVault = { navController.navigate(Screen.Vault.route) },
                        onOpenChat  = { jId -> navController.navigate(Screen.Chat.createRoute(jId)) },
                    )
                }

                composable(Screen.Graph.route) {
                    Box(Modifier.fillMaxSize().background(Background))
                }

                composable(Screen.Scan.route) {
                    ScanScreen(
                        onAnalysisReady = { jId, ingestId ->
                            navController.navigate(Screen.Analysis.createRoute(jId, ingestId))
                        },
                    )
                }

                composable(
                    route = Screen.Chat.route,
                    arguments = listOf(navArgument("jurisdictionId") { type = NavType.StringType }),
                ) { back ->
                    ChatScreen(jurisdictionId = back.arguments?.getString("jurisdictionId") ?: "")
                }

                composable(
                    route = Screen.Analysis.route,
                    arguments = listOf(
                        navArgument("jurisdictionId") { type = NavType.StringType },
                        navArgument("ingestId")       { type = NavType.StringType },
                    ),
                ) { back ->
                    AnalysisScreen(
                        jurisdictionId = back.arguments?.getString("jurisdictionId") ?: "",
                        ingestId       = back.arguments?.getString("ingestId") ?: "",
                        onBack         = { navController.popBackStack() },
                    )
                }

                composable(Screen.Vault.route) {
                    VaultScreen(onBack = { navController.popBackStack() })
                }
            }
        }
    }
}
