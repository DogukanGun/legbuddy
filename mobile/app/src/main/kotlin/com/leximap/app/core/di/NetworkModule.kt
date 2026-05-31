package com.leximap.app.core.di

import com.jakewharton.retrofit2.converter.kotlinx.serialization.asConverterFactory
import com.leximap.app.BuildConfig
import com.leximap.app.core.network.AuthInterceptor
import com.leximap.app.data.remote.api.AuthApiService
import com.leximap.app.data.remote.api.ComplianceApiService
import com.leximap.app.data.remote.api.JurisdictionApiService
import com.leximap.app.data.remote.api.ScrapingApiService
import com.leximap.app.data.remote.api.SearchApiService
import dagger.Module
import dagger.Provides
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import kotlinx.serialization.json.Json
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.logging.HttpLoggingInterceptor
import retrofit2.Retrofit
import java.util.concurrent.TimeUnit
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
object NetworkModule {

    @Provides
    @Singleton
    fun provideJson(): Json = Json {
        ignoreUnknownKeys = true
        isLenient = true
    }

    @Provides
    @Singleton
    fun provideOkHttpClient(authInterceptor: AuthInterceptor): OkHttpClient =
        OkHttpClient.Builder()
            .addInterceptor(authInterceptor)
            .addInterceptor(HttpLoggingInterceptor().apply {
                level = HttpLoggingInterceptor.Level.BODY
            })
            .connectTimeout(30, TimeUnit.SECONDS)
            .readTimeout(60, TimeUnit.SECONDS)
            .build()

    @Provides
    @Singleton
    fun provideRetrofit(okHttpClient: OkHttpClient, json: Json): Retrofit =
        Retrofit.Builder()
            .baseUrl(BuildConfig.BASE_URL)
            .client(okHttpClient)
            .addConverterFactory(json.asConverterFactory("application/json".toMediaType()))
            .build()

    @Provides
    @Singleton
    fun provideAuthApiService(retrofit: Retrofit): AuthApiService =
        retrofit.create(AuthApiService::class.java)

    @Provides
    @Singleton
    fun provideJurisdictionApiService(retrofit: Retrofit): JurisdictionApiService =
        retrofit.create(JurisdictionApiService::class.java)

    @Provides
    @Singleton
    fun provideScrapingApiService(retrofit: Retrofit): ScrapingApiService =
        retrofit.create(ScrapingApiService::class.java)

    @Provides
    @Singleton
    fun provideComplianceApiService(retrofit: Retrofit): ComplianceApiService =
        retrofit.create(ComplianceApiService::class.java)

    @Provides
    @Singleton
    fun provideSearchApiService(retrofit: Retrofit): SearchApiService =
        retrofit.create(SearchApiService::class.java)
}
