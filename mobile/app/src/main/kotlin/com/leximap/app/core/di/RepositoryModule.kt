package com.leximap.app.core.di

import com.leximap.app.data.repository.AuthRepositoryImpl
import com.leximap.app.data.repository.DocumentRepositoryImpl
import com.leximap.app.data.repository.JurisdictionRepositoryImpl
import com.leximap.app.domain.repository.AuthRepository
import com.leximap.app.domain.repository.DocumentRepository
import com.leximap.app.domain.repository.JurisdictionRepository
import dagger.Binds
import dagger.Module
import dagger.hilt.InstallIn
import dagger.hilt.components.SingletonComponent
import javax.inject.Singleton

@Module
@InstallIn(SingletonComponent::class)
abstract class RepositoryModule {

    @Binds @Singleton
    abstract fun bindAuthRepository(impl: AuthRepositoryImpl): AuthRepository

    @Binds @Singleton
    abstract fun bindJurisdictionRepository(impl: JurisdictionRepositoryImpl): JurisdictionRepository

    @Binds @Singleton
    abstract fun bindDocumentRepository(impl: DocumentRepositoryImpl): DocumentRepository
}
