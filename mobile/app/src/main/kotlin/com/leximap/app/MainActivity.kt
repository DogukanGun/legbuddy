package com.leximap.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import com.leximap.app.core.datastore.AuthTokenDataStore
import com.leximap.app.ui.navigation.AppNavGraph
import com.leximap.app.ui.theme.LexiMapTheme
import dagger.hilt.android.AndroidEntryPoint
import javax.inject.Inject

@AndroidEntryPoint
class MainActivity : ComponentActivity() {

    @Inject lateinit var tokenDataStore: AuthTokenDataStore

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            LexiMapTheme {
                AppNavGraph(tokenDataStore = tokenDataStore)
            }
        }
    }
}
