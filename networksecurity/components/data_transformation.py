import os
import sys
import pandas as pd
from sklearn.impute import KNNImputer
from sklearn.pipeline import Pipeline
import numpy as np
from networksecurity.constant.training_pipeline import TARGET_COLUMN, DATA_TRANSFORMATION_IMPUTER_PARAMS
from networksecurity.entity.artifact_entity import (
    DataValidationArtifact,
    DataTransformationArtifact
)
from networksecurity.entity.config_entity import DataTransformationConfig
from networksecurity.utils.main_utils.utils import save_numpy_array_data,save_object
from networksecurity.exception.exception import NetworkSecurityException
from networksecurity.logging.logger import logging

class DataTransformation:
    def __init__(self,
                data_validation_artifact:DataValidationArtifact,
                data_transformation_config:DataTransformationConfig):
        self.data_validation_artifact:DataValidationArtifact=data_validation_artifact
        self.data_transformation_config:DataTransformationConfig=data_transformation_config
    
    
    def read_data(file_path:str)->pd.DataFrame:
        try:
            return pd.read_csv(file_path)
        except Exception as e:
            raise NetworkSecurityException(e,sys)
        
    # Creating KNN Imputer - KNN Imputer will replace empty or np.nan values in the dataset by appropriate value calculated by averaging the nearest neighbour datapoints
    def get_data_transformer_object(cls)->Pipeline:
        '''
        It initialises a KNNImputer with the specified parameters from training_pipeline file and
        returns a pipeline object
        
        Args:
        cls:DataTransformation
        
        Returns:
        A pipeline object   
        '''
        try:
            imputer:KNNImputer=KNNImputer(**DATA_TRANSFORMATION_IMPUTER_PARAMS)
            logging.info(f"Initialised KNNImputer with {DATA_TRANSFORMATION_IMPUTER_PARAMS} paramters")
            processor:Pipeline=Pipeline([("imputer",imputer)])
            return processor
        except Exception as e:
            raise NetworkSecurityException(e,sys)
        
        
    def initiate_data_transformation(self)->DataTransformationArtifact:
        try:
            logging.info("Initiated Data Transformation")
            train_df=DataTransformation.read_data(self.data_validation_artifact.valid_train_file_path)
            test_df=DataTransformation.read_data(self.data_validation_artifact.valid_test_file_path)
            
            # Training dataframe
            input_feature_train_df=train_df.drop(columns=[TARGET_COLUMN])
            input_feature_target_train_df=train_df[TARGET_COLUMN]
            input_feature_target_train_df=input_feature_target_train_df.replace(-1,0)
            
            # Testing dataframe
            input_feature_test_df=test_df.drop(columns=[TARGET_COLUMN])
            input_feature_target_test_df=test_df[TARGET_COLUMN]
            input_feature_target_test_df=input_feature_target_test_df.replace(-1,0)
            
            processor=self.get_data_transformer_object()
            processor_object=processor.fit(input_feature_train_df)
            transformed_train_input_feature=processor_object.transform(input_feature_train_df)
            transformed_test_input_feature=processor_object.transform(input_feature_test_df)
            
            train_arr = np.c_[transformed_train_input_feature, np.array(input_feature_target_train_df)]
            test_arr = np.c_[transformed_test_input_feature, np.array(input_feature_target_test_df)]
            
            save_numpy_array_data(self.data_transformation_config.transformed_train_file_path,array=train_arr)
            save_numpy_array_data(self.data_transformation_config.transformed_test_file_path,array=test_arr)
            save_object(self.data_transformation_config.transformed_object_file_path,processor_object)
            # model pusher
            save_object("final_models/preprocessor.pkl",processor_object)
            
            data_transformation_artifact=DataTransformationArtifact(
                transformed_object_file_path=self.data_transformation_config.transformed_object_file_path,
                transformed_train_file_path=self.data_transformation_config.transformed_train_file_path,
                transformed_test_file_path=self.data_transformation_config.transformed_test_file_path
            )
            return data_transformation_artifact
        except Exception as e:
            raise NetworkSecurityException(e,sys)