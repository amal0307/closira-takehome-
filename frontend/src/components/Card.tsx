import { View, ViewProps } from "react-native";

interface CardProps extends ViewProps {
    className?: string;
}

export function Card({ className = "", children, ...rest }: CardProps) {
    return (
        <View
            className={`rounded-2xl bg-white border border-ink-100 p-4 ${className}`}
            {...rest}
        >
            {children}
        </View>
    );
}