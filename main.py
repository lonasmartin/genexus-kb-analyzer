import os
import sys
import argparse
import logging
from pathlib import Path
from datetime import datetime
from xml_parser import GeneXusParser
from file_generator import FileGenerator
from kb_tree import KbTreeBuilder
from code_review import CodeReview


logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('proceso.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class GeneXusExporter:
    def __init__(self, xml_path: str, output_dir: str = '.'):
        self.xml_path = Path(xml_path)
        self.output_dir = Path(output_dir)
        self.objects = []
        
        if not self.xml_path.exists():
            raise FileNotFoundError(f"XML file not found: {xml_path}")
        
        if self.xml_path.suffix.lower() != '.xml':
            raise ValueError(f"Invalid file type: {self.xml_path.suffix}. Only .xml files are allowed.")
    
    def process(self):
        logger.info(f"Starting processing: {self.xml_path.name}")
        logger.info(f"Output directory: {self.output_dir}")
        
        parser = GeneXusParser()
        self.objects = parser.parse_file(self.xml_path)
        
        logger.info(f"Parsed {len(self.objects)} objects from XML")
        
        file_gen = FileGenerator(self.output_dir)
        code_review = CodeReview()
        
        for obj in self.objects:
            try:
                file_path = file_gen.generate_object_file(obj)
                logger.info(f"Generated: {file_path}")
                code_review.analyze_object(obj)
            except Exception as e:
                logger.error(f"Error generating file for {obj.name}: {e}")
        
        logger.info(f"Generated {len(file_gen.get_generated_files())} object files")
        
        codereview_path = code_review.generate_json(self.output_dir)
        logger.info(f"Code review generated: {codereview_path}")
        
        tree_builder = KbTreeBuilder(self.output_dir)
        kbtree_path = tree_builder.generate_kbtree()
        
        logger.info(f"KB Tree generated: {kbtree_path}")
        
        logger.info("Processing completed successfully")
        
        return {
            'total_objects': len(self.objects),
            'generated_files': len(file_gen.get_generated_files()),
            'kbtree': kbtree_path,
            'codereview': str(codereview_path),
        }


def main():
    parser = argparse.ArgumentParser(
        description='GeneXus Export XML Processing Backend'
    )
    parser.add_argument(
        'xml_file',
        help='Path to GeneXus export XML file'
    )
    parser.add_argument(
        '--output', '-o',
        default='.',
        help='Output directory (default: current directory)'
    )
    
    args = parser.parse_args()
    
    try:
        exporter = GeneXusExporter(args.xml_file, args.output)
        result = exporter.process()
        
        print(f"\nProcessing complete!")
        print(f"Objects processed: {result['total_objects']}")
        print(f"Files generated: {result['generated_files']}")
        print(f"KB Tree: {result['kbtree']}")
        print(f"Code Review: {result['codereview']}")
        
    except FileNotFoundError as e:
        logger.error(str(e))
        sys.exit(1)
    except ValueError as e:
        logger.error(str(e))
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()