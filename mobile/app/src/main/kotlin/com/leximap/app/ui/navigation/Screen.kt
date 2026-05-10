package com.leximap.app.ui.navigation

sealed class Screen(val route: String) {
    object Login    : Screen("login")
    object Register : Screen("register")
    object Dashboard : Screen("dashboard")
    object Graph    : Screen("graph")
    object Scan     : Screen("scan")
    object Vault    : Screen("vault")

    object Chat : Screen("chat/{jurisdictionId}") {
        fun createRoute(jurisdictionId: String) = "chat/$jurisdictionId"
    }

    object Analysis : Screen("analysis/{jurisdictionId}/{ingestId}") {
        fun createRoute(jurisdictionId: String, ingestId: String) = "analysis/$jurisdictionId/$ingestId"
    }
}

val bottomNavScreens = listOf(Screen.Dashboard, Screen.Graph, Screen.Scan, Screen.Chat)
